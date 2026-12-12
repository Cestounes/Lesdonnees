FROM apache/airflow:3.4.0 as base
COPY requirements.txt /requirements.txt
RUN pip install --no-cache-dir -r /requirements.txt

COPY --chown=airflow:root dags/ /opt/airflow/dags/

FROM base as development

FROM base as production
