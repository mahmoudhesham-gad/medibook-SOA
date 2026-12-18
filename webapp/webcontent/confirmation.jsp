<%@ page contentType="text/html;charset=UTF-8" language="java" %>
<%@ page import="com.medibook.config.Config, com.google.gson.*, java.util.*" %>
<%
    if (session.getAttribute("patient_id") == null) {
        response.sendRedirect("login.jsp");
        return;
    }
    JsonObject booking = (JsonObject) request.getAttribute("booking");
    if (booking == null) {
        response.sendRedirect("doctors");
        return;
    }

    JsonObject doctor = booking.getAsJsonObject("doctor");
    JsonObject slot = booking.getAsJsonObject("slot");
    JsonObject invoice = booking.getAsJsonObject("invoice");
    String notifStatus = booking.has("notification") ? booking.get("notification").getAsString() : "SENT";
%>
<!DOCTYPE html>
<html>
<head>
    <title><%= Config.CLINIC_NAME %> - Booking Confirmation</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 700px; margin: 30px auto; padding: 20px; }
        .box { border: 1px solid #28a745; background: #f8fff9; padding: 20px; margin-top: 15px; border-radius: 5px; }
        .row { display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid #e2e8e4; }
        .btn { display: inline-block; padding: 10px 18px; background: #007bff; color: white; text-decoration: none; border-radius: 4px; margin-top: 20px; }
    </style>
</head>
<body>
    <h2>Appointment Confirmed!</h2>
    <div class="box">
        <div class="row"><span>Appointment Number:</span> <strong>#<%= booking.get("appointment_id").getAsInt() %></strong></div>
        <div class="row"><span>Doctor:</span> <strong><%= doctor.get("name").getAsString() %></strong></div>
        <div class="row"><span>Room:</span> <span><%= doctor.get("room").getAsString() %></span></div>
        <div class="row"><span>Date:</span> <strong><%= slot.get("slot_date").getAsString() %></strong></div>
        <div class="row"><span>Time:</span> <strong><%= slot.get("start_time").getAsString() %></strong></div>
        <div class="row"><span>Total to Pay:</span> <strong><%= String.format(Locale.US, "%.2f EGP", invoice.get("total").getAsDouble()) %></strong></div>
        <div class="row"><span>Notification Status:</span> <strong><%= notifStatus %></strong></div>
    </div>

    <a href="doctors" class="btn">Back to Doctors</a>
    <a href="my-appointments" class="btn" style="background:#28a745; margin-left:10px;">My Appointments</a>
</body>
</html>