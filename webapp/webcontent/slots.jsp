<%@ page contentType="text/html;charset=UTF-8" language="java" %>
<%@ page import="com.medibook.config.Config, com.google.gson.*, java.util.*" %>
<%
    if (session.getAttribute("patient_id") == null) {
        response.sendRedirect("login.jsp");
        return;
    }
    JsonObject doctor = (JsonObject) request.getAttribute("doctor");
    JsonArray slots = (JsonArray) request.getAttribute("slots");
    if (doctor == null || slots == null) {
        response.sendRedirect("doctors");
        return;
    }

    // Group slots by slot_date
    Map<String, List<JsonObject>> grouped = new LinkedHashMap<>();
    for (JsonElement el : slots) {
        JsonObject s = el.getAsJsonObject();
        String date = s.get("slot_date").getAsString();
        grouped.computeIfAbsent(date, k -> new ArrayList<>()).add(s);
    }
%>
<!DOCTYPE html>
<html>
<head>
    <title><%= Config.CLINIC_NAME %> - Available Slots</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 700px; margin: 30px auto; padding: 20px; }
        .date-box { border: 1px solid #ddd; padding: 15px; margin-top: 15px; border-radius: 5px; }
        .slot-btn { display: inline-block; padding: 8px 14px; margin: 5px; background: #28a745; color: white; border: none; border-radius: 4px; cursor: not-allowed; }
    </style>
</head>
<body>
    <p><a href="doctors">&larr; Back to Doctors</a></p>
    <h2>Available Slots for <%= doctor.get("name").getAsString() %></h2>
    <p>
        <strong>Specialty:</strong> <%= doctor.get("specialty").getAsString() %> |
        <strong>Room:</strong> <%= doctor.get("room").getAsString() %> |
        <strong>Fee:</strong> <%= String.format(Locale.US, "%.2f EGP", doctor.get("consultation_fee").getAsDouble()) %>
    </p>

    <% if (grouped.isEmpty()) { %>
        <p>No available slots for this doctor.</p>
    <% } else {
        for (Map.Entry<String, List<JsonObject>> entry : grouped.entrySet()) { %>
        <div class="date-box">
            <h4>Date: <%= entry.getKey() %></h4>
            <% for (JsonObject s : entry.getValue()) { %>
                <!-- In Phase 2, change this button into a link/form pointing to quote?doctor_id=...&slot_id=... -->
                <button class="slot-btn" title="Booking enabled in Phase 2">
                    <%= s.get("start_time").getAsString() %>
                </button>
            <% } %>
        </div>
    <%  }
    } %>
</body>
</html>