rule Suspicious_Test_Pattern
{
    meta:
        description = "Detects a harmless synthetic test pattern"
        author = "PDC Project Team"

    strings:
        $pattern = "SUSPICIOUS_TEST_PATTERN"

    condition:
        $pattern
}
