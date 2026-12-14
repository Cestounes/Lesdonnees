from airflow.sdk import dag, task
from datetime import datetime, timedelta
import utils.env_loader_util as envloader
@dag(
    dag_id="dag_prinv_env",
    schedule=timedelta(seconds=60),
    start_date=datetime(2025, 1, 1),
    catchup=False,
    tags=["example"]
)
def dag_print_env():
    
    @task()
    def print_all_env():
        print(envloader.MONGO_USERNAME)
        print(envloader.MONGO_PASSWORD)
        print(envloader.MONGO_AUTHSOURCE)
        print(envloader.MONGO_DB)
        print(envloader.MONGO_DOMAIN)
        print(envloader.MONGO_PORT)
        print(envloader.MUSIC_ROOT)
    print_all_env()
# dag_print_env()
