FROM maven:3.9-eclipse-temurin-21-alpine AS build

WORKDIR /build
COPY pom.xml .
COPY src ./src
COPY webcontent ./webcontent

RUN mvn clean package -DskipTests

FROM tomcat:10.1-jdk21-temurin-noble

RUN rm -rf /usr/local/tomcat/webapps/*
COPY --from=build /build/target/medibook-web.war /usr/local/tomcat/webapps/ROOT.war

EXPOSE 8080
CMD ["catalina.sh", "run"]
