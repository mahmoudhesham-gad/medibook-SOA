<%@ page contentType="text/html;charset=UTF-8" language="java" %>
<%@ page import="com.medibook.config.Config, com.google.gson.*, java.util.*" %>
<%
    if (session.getAttribute("patient_id") == null) {
        response.sendRedirect("login.jsp");
        return;
    }
    JsonObject doctor = (JsonObject) request.getAttribute("doctor");
    JsonObject slot = (JsonObject) request.getAttribute("slot");
    JsonObject quote = (JsonObject) request.getAttribute("quote");
    if (doctor == null || slot == null || quote == null) {
        response.sendRedirect("doctors");
        return;
    }

    String insurancePlan = (quote.has("insurance_plan") && !quote.get("insurance_plan").isJsonNull())
            ? quote.get("insurance_plan").getAsString()
            : "None";
%>
<!DOCTYPE html>
<html>
<head>
    <title><%= Config.CLINIC_NAME %> - Confirm Booking</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 700px; margin: 30px auto; padding: 20px; }
        .box { border: 1px solid #ddd; padding: 20px; margin-top: 15px; border-radius: 5px; }
        .row { display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid #eee; }
        .total { font-weight: bold; font-size: 1.1em; border-top: 2px solid #333; border-bottom: none; padding-top: 12px; }
        input[type="text"] { width: 100%; padding: 8px; margin-top: 6px; box-sizing: border-box; }
        .btn { padding: 10px 18px; background: #28a745; color: white; border: none; border-radius: 4px; cursor: pointer; font-size: 1em; margin-top: 15px; }
        .btn:hover { background: #218838; }
    </style>
</head>
<body>
    <p><a href="slots?doctor_id=<%= doctor.get("doctor_id").getAsInt() %>">&larr; Back to Slots</a></p>
    <h2>Booking Summary</h2>

    <div class="box">
        <p><strong>Doctor:</strong> <%= doctor.get("name").getAsString() %> (<%= doctor.get("specialty").getAsString() %>)</p>
        <p><strong>Room:</strong> <%= doctor.get("room").getAsString() %></p>
        <p><strong>Date &amp; Time:</strong> <%= slot.get("slot_date").getAsString() %> at <%= slot.get("start_time").getAsString() %></p>
    </div>

    <div class="box">
        <h3>Price Breakdown</h3>
        <div class="row">
            <span>Consultation Fee:</span>
            <span><%= String.format(Locale.US, "%.2f EGP", quote.get("consultation_fee").getAsDouble()) %></span>
        </div>
        <div class="row">
            <span>Loyalty Discount:</span>
            <span>- <%= String.format(Locale.US, "%.2f EGP", quote.get("loyalty_discount").getAsDouble()) %></span>
        </div>
        <div class="row">
            <span>Insurance Coverage (<%= insurancePlan %>):</span>
            <span>- <%= String.format(Locale.US, "%.2f EGP", quote.get("insurance_covered").getAsDouble()) %></span>
        </div>
        <div class="row">
            <span>Booking Fee:</span>
            <span>+ <%= String.format(Locale.US, "%.2f EGP", quote.get("booking_fee").getAsDouble()) %></span>
        </div>
        <div class="row total">
            <span>Total Due:</span>
            <span><%= String.format(Locale.US, "%.2f EGP", quote.get("total").getAsDouble()) %></span>
        </div>
    </div>

    <form action="book" method="post" class="box">
        <input type="hidden" name="doctor_id" value="<%= doctor.get("doctor_id").getAsInt() %>">
        <input type="hidden" name="slot_id" value="<%= slot.get("slot_id").getAsInt() %>">

        <label for="reason"><strong>Reason for Visit:</strong></label>
        <input type="text" id="reason" name="reason" placeholder="Enter reason for consultation" required>

        <button type="submit" class="btn">Confirm Booking</button>
    </form>
</body>
</html>