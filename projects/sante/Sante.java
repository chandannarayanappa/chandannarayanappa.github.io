import com.sun.net.httpserver.HttpServer;
import java.io.*;
import java.math.*;
import java.net.*;
import java.net.http.*;
import java.nio.file.*;
import java.time.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.function.Supplier;

/** Buyer nodes publish independent, dated quotes. A coordinator requests them concurrently. */
public final class Sante {
    static final Duration TIMEOUT = Duration.ofSeconds(2);
    static final HttpClient CLIENT = HttpClient.newBuilder().connectTimeout(TIMEOUT).build();
    static final ZoneId IST = ZoneId.of("Asia/Kolkata");

    static BigDecimal amount(String s) {
        if (!s.matches("[0-9]{1,7}([.][0-9]{1,2})?"))
            throw new IllegalArgumentException("Expected nonnegative amount with up to two decimals");
        return new BigDecimal(s);
    }

    record Quote(String buyer, String lot, LocalDate date, BigDecimal perQuintal,
                 BigDecimal transport, BigDecimal other) {
        static Quote read(String line) {
            String[] v = line.strip().split("\\|", -1);
            if (v.length != 6 || !v[0].matches("[\\p{L}\\p{M}0-9 ._-]{1,80}") ||
                    v[0].isBlank() || v[1].isBlank() || v[1].contains("\n"))
                throw new IllegalArgumentException("Bad offer");
            Quote q = new Quote(v[0].strip(), v[1], LocalDate.parse(v[2]),
                                amount(v[3]), amount(v[4]), amount(v[5]));
            if (q.perQuintal.signum() == 0) throw new IllegalArgumentException("Missing price");
            return q;
        }
        BigDecimal net(BigDecimal kg) {
            return perQuintal.multiply(kg).movePointLeft(2)
                .subtract(transport).subtract(other).setScale(2, RoundingMode.HALF_UP);
        }
    }

    static HttpServer node(int port, Supplier<String> source) throws IOException {
        HttpServer s = HttpServer.create(new InetSocketAddress("127.0.0.1", port), 32);
        s.createContext("/quote", exchange -> {
            try (exchange) {
                if (!exchange.getRequestMethod().equals("GET") ||
                    !exchange.getRequestURI().getPath().equals("/quote")) {
                    exchange.sendResponseHeaders(404, -1);
                    return;
                }
                byte[] bytes;
                try {
                    String data = source.get();
                    Quote.read(data);
                    bytes = data.getBytes(java.nio.charset.StandardCharsets.UTF_8);
                    if (bytes.length > 2048) throw new IllegalArgumentException();
                } catch (RuntimeException e) {
                    exchange.sendResponseHeaders(503, -1);
                    return;
                }
                exchange.getResponseHeaders().set("Cache-Control", "no-store");
                exchange.sendResponseHeaders(200, bytes.length);
                exchange.getResponseBody().write(bytes);
            }
        });
        s.start();
        return s;
    }

    record Result(String buyer, BigDecimal net) {}
    record Report(List<Result> ranked, Map<Integer, String> skipped) {}

    static Report compare(String lot, BigDecimal kg, LocalDate today, List<Integer> ports) {
        if (kg.signum() <= 0 || kg.compareTo(new BigDecimal("1000000")) > 0 ||
            ports.isEmpty() || ports.size() > 32 || new HashSet<>(ports).size() != ports.size())
            throw new IllegalArgumentException("Check quantity and unique ports");
        var pending = new LinkedHashMap<Integer, CompletableFuture<HttpResponse<String>>>();
        for (int p : ports) {
            if (p < 1 || p > 65535) throw new IllegalArgumentException("Invalid port");
            var req = HttpRequest.newBuilder(URI.create("http://127.0.0.1:" + p + "/quote"))
                    .timeout(TIMEOUT).GET().build();
            pending.put(p, CLIENT.sendAsync(req, HttpResponse.BodyHandlers.ofString())
                    .orTimeout(2200, TimeUnit.MILLISECONDS));
        }
        var rows = new ArrayList<Result>();
        var skipped = new TreeMap<Integer, String>();
        var buyers = new HashSet<String>();
        pending.forEach((port, call) -> {
            try {
                var response = call.join();
                if (response.statusCode() != 200) {
                    skipped.put(port, "unavailable");
                    return;
                }
                Quote q = Quote.read(response.body());
                if (!q.date.equals(today)) skipped.put(port, "wrong date");
                else if (!q.lot.equals(lot)) skipped.put(port, "different crop or grade");
                else if (!buyers.add(q.buyer)) skipped.put(port, "duplicate buyer");
                else rows.add(new Result(q.buyer, q.net(kg)));
            } catch (CompletionException e) {
                skipped.put(port, "timeout or connection failure");
            } catch (RuntimeException e) {
                skipped.put(port, "invalid quote");
            }
        });
        rows.sort(Comparator.comparing(Result::net).reversed().thenComparing(Result::buyer));
        return new Report(List.copyOf(rows), Map.copyOf(skipped));
    }

    public static void main(String[] args) throws Exception {
        if (args.length == 3 && args[0].equals("serve")) {
            Path file = Path.of(args[2]);
            node(Integer.parseInt(args[1]), () -> {
                try { return Files.readString(file); }
                catch (IOException e) { throw new UncheckedIOException(e); }
            });
        } else if (args.length >= 4 && args[0].equals("compare")) {
            Report report = compare(args[1], amount(args[2]), LocalDate.now(IST),
                Arrays.stream(args).skip(3).map(Integer::valueOf).toList());
            report.ranked.forEach(r -> System.out.println(r.buyer + " INR " + r.net));
            report.skipped.forEach((p, reason) -> System.err.println(p + " excluded: " + reason));
            if (report.ranked.isEmpty()) System.exit(2);
            if (!report.skipped.isEmpty()) System.exit(1);
        } else throw new IllegalArgumentException("serve PORT FILE or compare LOT KG PORT...");
    }
}
