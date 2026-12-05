package com.medibook.config;

public class Config {
    // TODO: Replace 7 with your actual Team Number T
    public static final int TEAM_NUMBER = 27;
    public static final String CLINIC_NAME = "MediBook-" + TEAM_NUMBER;

    // Microservice Base URLs (No hard-coded URLs in servlets)
    public static final String APPOINTMENT_SERVICE_URL = "http://localhost:5001";
    public static final String DOCTOR_SERVICE_URL      = "http://localhost:5002";
    public static final String BILLING_SERVICE_URL     = "http://localhost:5003";
    public static final String PATIENT_SERVICE_URL     = "http://localhost:5004";
    public static final String NOTIFICATION_SERVICE_URL= "http://localhost:5005";
}