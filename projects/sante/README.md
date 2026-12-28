# Sante · ಸಂತೆ

[Compare buyer offers in Kannada or English](https://chandannarayanappa.github.io/farmers/#sante)

A higher price can leave less after transport. For a synthetic 500 kg lot at ₹2,400 per quintal with ₹500 of expenses, the farmer receives ₹11,500. A ₹2,600 quote with ₹1,750 of expenses leaves ₹11,250. Confirm the actual grade, quantity accepted, fees and payment terms before a sale. This compares sale proceeds, excluding growing costs.

## Run independent quote processes

Use JDK 21. Compile and run the HTTP integration checks first.

    javac Sante.java SanteTest.java
    java SanteTest

Create two synthetic buyer files on a POSIX shell. Each UTF-8 record contains buyer, crop-grade key, India date, rupees per quintal, total transport and other total expenses. Separate fields with a vertical bar. Use expenses for the same quantity in both files.

    today=$(TZ=Asia/Kolkata date +%F)
    echo "Kolar|tomato-A|$today|2400|400|100" > a.txt
    echo "Malur|tomato-A|$today|2600|1600|150" > b.txt

Run each server in its own terminal, then run the comparison in a third terminal.

    java Sante serve 8101 a.txt
    java Sante serve 8102 b.txt
    java Sante compare tomato-A 500 8101 8102

The coordinator queries up to 32 loopback ports in parallel. It rejects off-date, incompatible and malformed offers, keeps the first valid quote per buyer in port order and reports skipped nodes. Exit codes are 0 for complete, 1 for partial and 2 for no usable quotes. Each node rereads its file per request. Stop a server to simulate an outage. Replace files atomically when editing them.

Prices are multiplied by kilograms divided by 100. Costs are subtracted once and results rounded to paise. The browser calculator runs independently on manual offers. The Java demo uses trusted local processes and no real buyer feeds. Production operation would require authenticated sources, monitoring and independent validation of buyer terms.
