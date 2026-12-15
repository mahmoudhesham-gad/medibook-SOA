<%@ page contentType="text/html;charset=UTF-8" language="java" %>
<%@ page import="com.medibook.config.Config, com.google.gson.*, java.util.*" %>
<%
    if (session.getAttribute("patient_id") == null) {
        response.sendRedirect("login.jsp");
        return;
    }
    JsonArray doctors = (JsonArray) request.getAttribute("doctors");
    if (doctors == null) {
        response.sendRedirect("doctor-dashboard");
        return;
    }

    JsonArray appointments = (JsonArray) request.getAttribute("appointments");
    Integer selectedDoctorId = (Integer) request.getAttribute("selectedDoctorId");
    String selectedDate = (String) request.getAttribute("selectedDate");
    if (selectedDate == null) {
        selectedDate = "2026-12-27";
    }
%>
<!DOCTYPE html>
<html>
<head>
    <title><%= Config.CLINIC_NAME %> - Doctor Dashboard</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 850px; margin: 30px auto; padding: 20px; }
        .nav { display: flex; justify-content: space-between; margin-bottom: 20px; }
        .nav a { margin-right: 15px; text-decoration: none; color: #007bff; }
        .filter-box { border: 1px solid #ddd; padding: 15px; border-radius: 5px; background: #f9f9f9; display: flex; gap: 15px; align-items: end; }
        .filter-box label { display: block; font-weight: bold; margin-bottom: 4px; }
        .filter-box select, .filter-box input { padding: 8px; border: 1px solid #ccc; border-radius: 4px; }
        .btn-primary { background: #007bff; color: white; border: none; padding: 9px 16px; border-radius: 4px; cursor: pointer; }
        .btn-complete { background: #28a745; color: white; border: none; padding: 6px 12px; border-radius: 4px; cursor: pointer; }
        .btn-complete:hover { background: #218838; }
        .alert { background: #d4edda; color: #155724; padding: 10px 15px; border-radius: 4px; margin: 15px 0; }
        table { width: 100%; border-collapse: collapse; margin-top: 20px; }
        th, td { border: 1px solid #ddd; padding: 10px; text-align: left; }
        th { background: #f4f4f4; }
    </style>
</head>
<body>
    <div class="nav">
        <div>
            <a href="doctors">&larr; Browse Doctors</a>
            <a href="my-appointments">My Appointments</a>
        </div>
        <a href="logout">Logout</a>
    </div>

    <h2>Doctor Dashboard (F1)</h2>

    <% if ("completed".equals(request.getParameter("msg"))) { %>
        <div class="alert">Appointment marked as COMPLETED and patient visit count updated.</div>
    <% } %>

    <form action="doctor-dashboard" method="get" class="filter-box">
        <div>
            <label for="doctor_id">Doctor:</label>
            <select id="doctor_id" name="doctor_id" required>
                <% for (JsonElement el : doctors) {
                    JsonObject d = el.getAsJsonObject();
                    int dId = d.get("doctor_id").getAsInt();
                    boolean isSelected = (selectedDoctorId != null && selectedDoctorId == dId);
                %>
                    <option value="<%= dId %>" <%= isSelected ? "selected" : "" %>>
                        <%= d.get("name").getAsString() %> (<%= d.get("specialty").getAsString() %>)
                    </option>
                <% } %>
            </select>
        </div>

        <div>
            <label for="date">Date:</label>
            <input type="date" id="date" name="date" value="<%= selectedDate %>" required>
        </div>

        <button type="submit" class="btn-primary">View Schedule</button>
    </form>

    <% if (appointments != null) { %>
        <% if (appointments.size() == 0) { %>
            <p style="margin-top:20px;">No appointments found for this doctor on <strong><%= selectedDate %></strong>.</p>
        <% } else { %>
            <table>
                <thead>
                    <tr>
                        <th>Appt #</th>
                        <th>Time</th>
                        <th>Patient</th>
                        <th>Reason</th>
                        <th>Status</th>
                        <th>Action</th>
                    </tr>
                </thead>
                <tbody>
                    <% for (JsonElement el : appointments) {
                        JsonObject appt = el.getAsJsonObject();
                        int apptId = appt.get("appointment_id").getAsInt();
                        String status = appt.get("status").getAsString();

                        String timeLabel = appt.has("slot") && appt.get("slot").isJsonObject()
                                ? appt.getAsJsonObject("slot").get("start_time").getAsString()
                                : (appt.has("start_time") ? appt.get("start_time").getAsString() : "Slot #" + appt.get("slot_id").getAsInt());

                        String patientLabel = appt.has("patient") && appt.get("patient").isJsonObject()
                                ? appt.getAsJsonObject("patient").get("name").getAsString()
                                : (appt.has("patient_name") ? appt.get("patient_name").getAsString() : "Patient #" + appt.get("patient_id").getAsInt());

                        String reason = (appt.has("reason") && !appt.get("reason").isJsonNull())
                                ? appt.get("reason").getAsString() : "-";
                    %>
                    <tr>
                        <td>#<%= apptId %></td>
                        <td><%= timeLabel %></td>
                        <td><%= patientLabel %></td>
                        <td><%= reason %></td>
                        <td><strong><%= status %></strong></td>
                        <td>
                            <% if ("CONFIRMED".equalsIgnoreCase(status)) { %>
                                <form action="doctor-dashboard" method="post" style="margin:0;">
                                    <input type="hidden" name="appointment_id" value="<%= apptId %>">
                                    <input type="hidden" name="doctor_id" value="<%= selectedDoctorId %>">
                                    <input type="hidden" name="date" value="<%= selectedDate %>">
                                    <button type="submit" class="btn-complete">Mark completed</button>
                                </form>
                            <% } else { %>
                                &mdash;
                            <% } %>
                        </td>
                    </tr>
                    <% } %>
                </tbody>
            </table>
        <% } %>
    <% } %>
</body>
</html>