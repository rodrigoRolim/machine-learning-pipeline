FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    openjdk-21-jre \
    wget \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

ENV JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64
ENV PATH="${JAVA_HOME}/bin:${PATH}"

RUN pip install --no-cache-dir pyspark==3.5.5

RUN cd /opt && \
    wget -q https://repo1.maven.org/maven2/org/apache/hadoop/hadoop-aws/3.3.4/hadoop-aws-3.3.4.jar && \
    wget -q https://repo1.maven.org/maven2/com/amazonaws/aws-java-sdk-bundle/1.12.262/aws-java-sdk-bundle-1.12.262.jar && \
    mv hadoop-aws-3.3.4.jar /usr/local/lib/python3.11/site-packages/pyspark/jars/ && \
    mv aws-java-sdk-bundle-1.12.262.jar /usr/local/lib/python3.11/site-packages/pyspark/jars/ && \
    wget -q https://repo1.maven.org/maven2/org/apache/iceberg/iceberg-spark-runtime-3.5_2.12/1.9.0/iceberg-spark-runtime-3.5_2.12-1.9.0.jar && \
    mv iceberg-spark-runtime-3.5_2.12-1.9.0.jar /usr/local/lib/python3.11/site-packages/pyspark/jars/

WORKDIR /opt/project