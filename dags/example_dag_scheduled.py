from airflow.sdk import dag, task
from datetime import datetime, timedelta

@dag(
    dag_id="dag_every_5_seconds",
    schedule=timedelta(seconds=30),
    start_date=datetime(2025, 1, 1),
    catchup=False,
    tags=["example"]
)
def dag_every_5_seconds():
    
    @task()
    def print_hello():
        print("Hello every 5 seconds!")
    
    print_hello()

# dag = dag_every_5_seconds()
