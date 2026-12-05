<%@ page contentType="text/html;charset=UTF-8" language="java" %>
<%@ page import="com.medibook.config.Config" %>
<!DOCTYPE html>
<html>
<head>
    <title><%= Config.CLINIC_NAME %> - Error</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 500px; margin: 50px auto; padding: 20px; border: 1px solid #e0b4b4; background: #fff6f6; }
        h2 { color: #9f3a38; }
    </style>
</head>
<body>
    <h2>Something went wrong</h2>
    <p><%= request.getAttribute("errorMessage") != null ? request.getAttribute("errorMessage") : "An unexpected error occurred." %></p>
    <p><a href="javascript:history.back()">Go Back</a> | <a href="login.jsp">Login Page</a></p>
</body>
</html>