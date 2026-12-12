FROM apache/airflow:3.4.0 as base
COPY requirements.txt /requirements.txt
RUN pip install --no-cache-dir -r /requirements.txt

COPY --chown=airflow:root dags/ /opt/airflow/dags/

FROM base AS test
ENV AIRFLOW__CORE__LOAD_EXAMPLES=False
RUN airflow db migrate
RUN python <<'EOF'
import sys
try:
    from airflow.dag_processing.dagbag import DagBag  # Airflow 3.1+
except ImportError:
    from airflow.models import DagBag
bag = DagBag(dag_folder="/opt/airflow/dags", include_examples=False)
print(f"Loaded {len(bag.dags)} DAGs: {sorted(bag.dags)}")
for path, err in bag.import_errors.items():
    print(f"IMPORT ERROR in {path}:\n{err}")
if bag.import_errors or not bag.dags:
    sys.exit(1)
EOF

FROM base AS runtime