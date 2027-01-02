# Monitoring with Prometheus and Grafana

Monitoring is a main part of **AI Observability Dashboard**. It answers four questions at a glance: is it working, is it fast, what does it cost, and can the answers be trusted?

![The monitoring dashboard, drawn from sample data](dashboard.png)

*Preview drawn from sample data. It is not a Grafana screenshot or a real result: replace `docs/dashboard.png` with your own screenshot when the project is running.*

## How it works

```mermaid
flowchart LR
  V[Visitor asks] --> A[App]
  A --> M[AI model]
  A -- "/metrics/ every 15 s" --> P[Prometheus: stores the numbers]
  P --> G[Grafana: draws the dashboard]
  G --> R[Grafana alerts: checked every minute]
```

- **The app** counts each request, its time, tokens, cost and sources (`app/metrics.py`).
- **Prometheus** reads those numbers every 15 seconds and keeps them.
- **Grafana** turns them into the dashboard and checks the six alerts every minute. Both are set up from files, so nobody has to build them by hand.

## See it on your PC

You need Docker Desktop, with Ubuntu (WSL) turned on under Settings > Resources > WSL integration. Stop `quickstart.sh` first (Ctrl+C), because both use port 8000.

```bash
docker compose -f docker-compose.yml -f monitoring/demo.yml up -d --build
```

1. Open http://localhost:3000. The dashboard opens by itself.
2. At the top, choose **Data = demo**. These are made-up numbers, so wait about 10 minutes for the charts to fill.
3. Open http://localhost:8000, ask a few questions that use the project's name (such as "What is AI Observability Dashboard?"), then choose **Data = app** to see your real numbers.
4. In Grafana, open **Alerting > Alert rules**: the six alerts are in the **Alerts** folder.
5. Open http://localhost:9090/targets: **app** should say **UP**.

Stop it all: `docker compose -f docker-compose.yml -f monitoring/demo.yml down`

To change the dashboard, sign in to Grafana as `admin` with `GRAFANA_PASSWORD` from `.env` (on a PC it is `admin` if that is empty).

## Put it online

1. Send the changes to GitHub: `git add -A && git commit -m "Add monitoring" && git push`.
2. GitHub > **Actions**: wait for **ci** to pass, then open **deploy** > **Run workflow** if it did not start by itself.
3. The deploy starts Prometheus and Grafana next to the app, with the dashboard and alerts already in place.
4. Open Grafana from the Agents Hub (the project page > **Project code** > **Grafana**). It has no public address; only people with the right get in.
5. Ask the live app three questions. Within a minute, **Questions** and **AI cost** go up. That proves the whole chain works.

On a very small server (1 GB) monitoring can be left out with `MONITORING_REPLICAS=0`. The made-up numbers are never deployed.

## Watch another app too

The dashboard can also show the [Quarterly Earnings Summarizer](https://github.com/kayodekosi/quarterly-earnings-summarizer). The two stay separate projects; this one only reads the numbers that the other publishes.

1. In the earnings project: `APP_PORT=8001 docker compose up -d --build app`
2. Here: `docker compose -f docker-compose.yml -f monitoring/with-earnings.yml up -d --build`
3. At http://localhost:9090/targets, **earnings** should say **UP**. In Grafana choose **Data = earnings**.

To add any other app, copy `monitoring/targets/earnings.yml` and change the port and the name. It must publish the same metrics (`app/metrics.py`).

## What the dashboard shows

| Section | What it tells you | Good looks like |
|---|---|---|
| At a glance | status, questions, success, speed, cost, answers without a source | every number green |
| Goals and alerts | success against the 99% goal, answer times, the state of all six alerts | 99% or more, every alert normal |
| Traffic and speed | questions by result; typical and slowest times | typical under 3 s, slowest 5% under 8 s |
| AI model | cost, tokens and speed of each model, side by side | the cheapest model that meets the goals |
| Quality and safety | answers without a source, and why requests were refused | under 10% without a source |
| Service health | copies running, processor and memory | steady lines |

**About "answers without a source":** the app compares each answer with the passages it was given (`app/citations.py`). It counts here when it has no source, points to one that does not exist, or has a figure that its source does not contain. The last two are also blocked. The check covers figures, not the truth of the words around them: for that you need a test set, see `eval/`.

## Alerts

The alerts are Grafana's own. Grafana checks them every minute and shows them on the dashboard and under **Alerting > Alert rules**.

| Alert | Raised when | First thing to do |
|---|---|---|
| App is down | no copy of the app answers for 2 minutes | read the app's logs |
| Many errors | over 5% of questions fail for 5 minutes | check the AI service, key and credit |
| Slow answers | the slowest 5% take over 8 seconds for 10 minutes | try a faster model |
| High AI cost | over $1 in an hour | look for unusual traffic |
| Answers without a source | over 20% of 10 or more answers, for 5 minutes | read those answers |
| Possible attack | over 5 attempts to change the AI's rules in 15 minutes | limit that traffic |

**Change a limit:** edit `params` in `monitoring/grafana/provisioning/alerting/alerts.yml`, then restart Grafana (`docker compose restart grafana`) or deploy again. Alerts that come from a file cannot be edited on the Grafana page.

**See one work:** run `docker compose stop app`. After about 3 minutes **App is down** turns red. Start it again with `docker compose start app`.

**E-mail or Slack:** sign in to Grafana as `admin` and open **Alerting > Contact points**. Slack needs a webhook link. E-mail also needs a mail server, set with Grafana's `GF_SMTP_...` lines in `.env`. On the server, Grafana is kept away from the internet for safety, so alerts show in Grafana but are not sent out.

## Files

| File | Purpose |
|---|---|
| `app/metrics.py` | counts tokens, cost, time and sources of each AI call |
| `monitoring/prometheus.yml` | what Prometheus reads |
| `monitoring/grafana/dashboards/app.json` | the dashboard |
| `monitoring/grafana/provisioning/alerting/alerts.yml` | Grafana's alerts and their limits |
| `app/citations.py` | checks the sources of each answer |
| `monitoring/with-earnings.yml`, `targets/` | adds the earnings project |
| `monitoring/demo.yml`, `demo_metrics.py` | made-up numbers for practice |
