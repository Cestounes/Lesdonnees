FROM apache/airflow:3.4.0 as base
COPY requirements.txt /requirements.txt
RUN pip install --no-cache-dir -r /requirements.txt

FROM base as production
COPY ./dags/ /opt/airflow/dags/