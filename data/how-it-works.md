# How it works

Step 1: A person asks the app a question. The app finds the most similar passages and sends them to the AI model.
Step 2: The app counts the tokens, cost, time and errors of the call, for each model.
Step 3: The app checks the answer's sources. Each citation must exist, and every figure must be in the passage cited next to it. An answer that fails is blocked.
Step 4: Prometheus reads these numbers every 15 seconds and stores them. It can also read other apps that publish the same numbers.
Step 5: Grafana shows them in a dashboard and checks six alerts every minute.

Tools: Python, FastAPI, PostgreSQL with pgvector, Prometheus, Grafana, Docker.
