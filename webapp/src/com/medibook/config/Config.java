package com.medibook.config;

public class Config {
    private static String env(String key, String fallback) {
        String val = System.getenv(key);
        return (val != null && !val.isBlank()) ? val : fallback;
    }

    public static final int TEAM_NUMBER = 27;
    public static final String CLINIC_NAME = "MediBook-" + TEAM_NUMBER;
    public static final int LOYALTY_THRESHOLD = 3 + (TEAM_NUMBER % 3);

    // Microservice Base URLs (overridable via environment variables for Docker)
    public static final String APPOINTMENT_SERVICE_URL  = env("APPOINTMENT_URL", "http://localhost:5001");
    public static final String DOCTOR_SERVICE_URL       = env("DOCTOR_URL", "http://localhost:5002");
    public static final String BILLING_SERVICE_URL      = env("BILLING_URL", "http://localhost:5003");
    public static final String PATIENT_SERVICE_URL      = env("PATIENT_URL", "http://localhost:5004");
    public static final String NOTIFICATION_SERVICE_URL = env("NOTIFICATION_URL", "http://localhost:5005");
}