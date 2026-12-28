import java.time.*;
import java.util.*;
import java.util.concurrent.atomic.AtomicReference;

public class SanteTest {
    static void check(boolean ok) { if (!ok) throw new AssertionError(); }
    public static void main(String[] args) throws Exception {
        var date = LocalDate.of(2026, 1, 1);
        var offer = new AtomicReference<>("Kolar|tomato-A|2026-01-01|2400|400|100");
        var first = Sante.node(0, offer::get);
        var second = Sante.node(0, () -> "Malur|tomato-A|2026-01-01|2600|1600|150");
        var ports = List.of(first.getAddress().getPort(), second.getAddress().getPort());
        try {
            var kg = Sante.amount("500");
            var report = Sante.compare("tomato-A", kg, date, ports);
            check(report.ranked().size() == 2 && report.ranked().getFirst().buyer().equals("Kolar"));
            check(report.ranked().getFirst().net().toPlainString().equals("11500.00"));
            check(Sante.compare("tomato-B", kg, date, ports).skipped().size() == 2);
            check(Sante.compare("tomato-A", kg, date.plusDays(1), ports).ranked().isEmpty());
            offer.set("malformed");
            check(Sante.compare("tomato-A", kg, date, ports).ranked().size() == 1);
            first.stop(0);
            check(Sante.compare("tomato-A", kg, date, ports).skipped().size() == 1);
            System.out.println("Quote ranking, grade, date, invalid input and outage checks passed");
        } finally { first.stop(0); second.stop(0); }
    }
}
