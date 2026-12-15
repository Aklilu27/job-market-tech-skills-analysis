
# GROUP H - BIG DATA PROJECT

## Project Title
Job Market and Tech Skills Demand Analysis Using
Big Data Analytics and Machine Learning

## 1. Project Overview

This project analyzes job market data and identifies
the most demanded technology skills using Big Data
Analytics, Machine Learning, and Natural Language
Processing.

The project uses Apache Spark for large-scale data
processing and Apache Zeppelin for interactive
data analysis.

## 2. Technologies Used

- Docker Desktop
- Apache Spark 3.5.10
- Apache Zeppelin 0.12.1
- PySpark
- Python
- Natural Language Processing
- Power BI
- Machine Learning

## 3. Project Structure

BigDataProject/
|
|-- docker-compose.yml
|-- README.md
|
|-- config/
|   |-- spark-defaults.conf
|
|-- dataset/
|   |-- raw/
|   |-- processed/
|
|-- notebooks/
|
|-- logs/

## 4. Requirements

Install Docker Desktop on Windows.

Make sure Docker Desktop is running before
executing Docker commands.

Java, Python, Spark, PySpark, and Zeppelin do not
need separate Windows installations for this
container-based environment.

## 5. Start the Environment

Open PowerShell and navigate to the project folder:

cd C:\BigDataProject

Validate the Docker configuration:

docker compose config

Build and start the environment:

docker compose up -d

Check the containers:

docker compose ps

## 6. Access Apache Zeppelin

Open your browser:

http://localhost:8080

Create a new notebook and select the PySpark
interpreter.

## 7. Test Spark

Run this code inside a Zeppelin notebook:

%pyspark

print("Spark Version:", spark.version)

data = [
    ("Python Developer", "Python", 35000),
    ("Data Analyst", "SQL", 28000),
    ("Web Developer", "React", 30000)
]

df = spark.createDataFrame(
    data,
    ["JobTitle", "Skill", "Salary"]
)

df.show()

## 8. Access Local Datasets

Place your CSV datasets inside:

dataset/raw/

Example:

dataset/raw/jobs.csv

Read the CSV file using PySpark:

%pyspark

df = spark.read \
    .option("header", "true") \
    .option("inferSchema", "true") \
    .csv("/data/raw/jobs.csv")

df.show()

## 9. Save Processed Datasets

Save processed data in Parquet format:

%pyspark

df.write \
    .mode("overwrite") \
    .parquet("/data/processed/jobs")

The output will be available in:

dataset/processed/jobs/

## 10. Docker Commands

Start containers:

docker compose up -d

Stop containers:

docker compose down

Check containers:

docker compose ps

View Zeppelin logs:

docker compose logs zeppelin

View all logs:

docker compose logs

## 11. Team Collaboration

All Group H members should use the same project
folder structure and Docker configuration.

Datasets should be placed in dataset/raw.

Processed datasets should be saved in
dataset/processed.

Zeppelin notebooks should be stored in notebooks.

## 12. Important Notes

- Keep Docker Desktop running.
- Do not delete the Spark Docker volume.
- Keep original datasets inside dataset/raw.
- Store processed results inside dataset/processed.
- Do not upload private credentials to GitHub.
# job-market-tech-skills-analysis
# job-market-tech-skills-analysis
