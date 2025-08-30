from folder.job import Job
from folder.ml_jobs import cluster_jobs

with Job(teardown=True) as bot:
    bot.land_page()
    bot.find_job()

# Run ML clustering
cluster_jobs("jobs.csv", clusters=3)
