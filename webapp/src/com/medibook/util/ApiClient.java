package com.medibook.util;

import com.google.gson.Gson;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;

public class ApiClient {
    private static final HttpClient client = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(3))
            .build();
    public static final Gson gson = new Gson();

    public static class ApiResponse {
        public int statusCode;
        public String body;
        public String errorMessage;

        public boolean isSuccess() {
            return statusCode >= 200 && statusCode < 300;
        }
    }

    public static ApiResponse get(String url) {
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(url))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build();
        return send(request);
    }

    public static ApiResponse post(String url, Object payloadObj) {
        String jsonBody = gson.toJson(payloadObj);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(url))
                .timeout(Duration.ofSeconds(5))
                .header("Content-Type", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(jsonBody))
                .build();
        return send(request);
    }

    private static ApiResponse send(HttpRequest request) {
        ApiResponse res = new ApiResponse();
        try {
            HttpResponse<String> response = client.send(request, HttpResponse.BodyHandlers.ofString());
            res.statusCode = response.statusCode();
            res.body = response.body();

            if (!res.isSuccess()) {
                res.errorMessage = extractErrorMessage(res.body, res.statusCode);
            }
        } catch (IOException | InterruptedException e) {
            // Ground rule: friendly message if a service is down
            res.statusCode = 503;
            res.errorMessage = "This service is temporarily unavailable, please try again";
        }
        return res;
    }

    private static String extractErrorMessage(String body, int status) {
        try {
            JsonObject root = JsonParser.parseString(body).getAsJsonObject();
            if (root.has("error") && root.getAsJsonObject("error").has("message")) {
                return root.getAsJsonObject("error").get("message").getAsString();
            }
        } catch (Exception ignored) {}
        return "Request failed with status code " + status;
    }
}