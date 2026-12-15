<%@ page contentType="text/html;charset=UTF-8" language="java" %>
<%@ page import="com.medibook.config.Config, com.google.gson.*, java.util.*" %>
<%
    if (session.getAttribute("patient_id") == null) {
        response.sendRedirect("login.jsp");
        return;
    }
    JsonArray appointments = (JsonArray) request.getAttribute("appointments");
    JsonObject profile = (JsonObject) request.getAttribute("profile");
    if (appointments == null) {
        response.sendRedirect("my-appointments");
        return;
    }
%>
<!DOCTYPE html>
<html>
<head>
    <title><%= Config.CLINIC_NAME %> - My Appointments</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 850px; margin: 30px auto; padding: 20px; }
        .nav { display: flex; justify-content: space-between; margin-bottom: 20px; }
        .nav a { margin-right: 15px; text-decoration: none; color: #007bff; }
        .alert { background: #d4edda; color: #155724; padding: 10px 15px; border-radius: 4px; margin-bottom: 15px; }
        table { width: 100%; border-collapse: collapse; margin-top: 15px; }
        th, td { border: 1px solid #ddd; padding: 10px; text-align: left; }
        th { background: #f4f4f4; }
        .badge { padding: 4px 8px; border-radius: 4px; font-size: 0.85em; font-weight: bold; color: white; }
        .CONFIRMED { background: #28a745; }
        .CANCELLED { background: #dc3545; }
        .COMPLETED { background: #6c757d; }
        .btn-cancel { background: #dc3545; color: white; border: none; padding: 6px 12px; border-radius: 4px; cursor: pointer; }
        .btn-cancel:hover { background: #c82333; }
    </style>
</head>
<body>
    <div class="nav">
        <div>
            <a href="doctors">&larr; Browse Doctors</a>
            <a href="doctor-dashboard">Doctor Dashboard</a>
        </div>
        <a href="logout">Logout</a>
    </div>

    <h2>My Appointments</h2>
    <% if (profile != null && profile.has("completed_visits")) { %>
        <p>
            <strong>Patient:</strong> <%= profile.has("name") ? profile.get("name").getAsString() : "" %> |
            <strong>Completed Visits:</strong> <%= profile.get("completed_visits").getAsInt() %>
            (Loyalty discount unlocks at <%= Config.LOYALTY_THRESHOLD %> visits)
        </p>
    <% } %>

    <% if ("cancelled".equals(request.getParameter("msg"))) { %>
        <div class="alert">Appointment cancelled successfully. The time slot has been released.</div>
    <% } %>

    <% if (appointments.size() == 0) { %>
        <p>You have no appointments yet. <a href="doctors">Book one now</a>.</p>
    <% } else { %>
        <table>
            <thead>
                <tr>
                    <th>ID</th>
                    <th>Doctor</th>
                    <th>Date &amp; Time</th>
                    <th>Reason</th>
                    <th>Total</th>
                    <th>Status</th>
                    <th>Action</th>
                </tr>
            </thead>
            <tbody>
                <% for (JsonElement el : appointments) {
                    JsonObject appt = el.getAsJsonObject();
                    int apptId = appt.get("appointment_id").getAsInt();
                    String status = appt.get("status").getAsString();

                    // Handles both nested objects or flat fields returned by Appointment Service
                    String doctorLabel = appt.has("doctor") && appt.get("doctor").isJsonObject()
                            ? appt.getAsJsonObject("doctor").get("name").getAsString()
                            : (appt.has("doctor_name") ? appt.get("doctor_name").getAsString() : "Doctor #" + appt.get("doctor_id").getAsInt());

                    String dateTimeLabel;
                    if (appt.has("slot") && appt.get("slot").isJsonObject()) {
                        JsonObject s = appt.getAsJsonObject("slot");
                        dateTimeLabel = s.get("slot_date").getAsString() + " " + s.get("start_time").getAsString();
                    } else if (appt.has("slot_date") && appt.has("start_time")) {
                        dateTimeLabel = appt.get("slot_date").getAsString() + " " + appt.get("start_time").getAsString();
                    } else {
                        dateTimeLabel = "Slot #" + appt.get("slot_id").getAsInt();
                    }

                    String reason = (appt.has("reason") && !appt.get("reason").isJsonNull())
                            ? appt.get("reason").getAsString() : "-";

                    String totalLabel = "-";
                    if (appt.has("invoice") && appt.get("invoice").isJsonObject()) {
                        totalLabel = String.format(Locale.US, "%.2f EGP", appt.getAsJsonObject("invoice").get("total").getAsDouble());
                    } else if (appt.has("total") && !appt.get("total").isJsonNull()) {
                        totalLabel = String.format(Locale.US, "%.2f EGP", appt.get("total").getAsDouble());
                    }
                %>
                <tr>
                    <td>#<%= apptId %></td>
                    <td><%= doctorLabel %></td>
                    <td><%= dateTimeLabel %></td>
                    <td><%= reason %></td>
                    <td><%= totalLabel %></td>
                    <td><span class="badge <%= status %>"><%= status %></span></td>
                    <td>
                        <% if ("CONFIRMED".equalsIgnoreCase(status)) { %>
                            <form action="cancel-appointment" method="post" style="margin:0;"
                                  onsubmit="return confirm('Cancel appointment #<%= apptId %>?');">
                                <input type="hidden" name="appointment_id" value="<%= apptId %>">
                                <button type="submit" class="btn-cancel">Cancel</button>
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
</body>
</html>