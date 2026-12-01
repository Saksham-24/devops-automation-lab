# Task 3: Centralized Logging Pipeline Notes (ELK Stack + Filebeat)

## Pipeline Architecture

```
Flask Microservice (app.py)
  │ stdout structured JSON:
  │ {"timestamp": "...", "level": "INFO", "service": "demo-app", "event": "lab_log_demo", "message": "..."}
  ▼
Filebeat (Container Harvester)
  │ Enriches with Docker container & host metadata
  │ Ships over Beats protocol -> logstash:5044
  ▼
Logstash (Transformation Pipeline)
  │ Parses JSON payload -> app_event.*
  │ Normalizes @timestamp
  │ Tags pipeline: "lab3-centralized-logging"
  ▼
Elasticsearch (Index: lab3-logs-YYYY.MM.dd)
  │
  ▼
Kibana Discover (http://localhost:5601, Data View: lab3-logs-*)
```

## Example Logstash Pipeline (`logstash.conf`)

```conf
input {
  beats {
    port => 5044
  }
}

filter {
  json {
    source => "message"
    target => "app_event"
    skip_on_invalid_json => true
  }
  mutate {
    add_field => { "pipeline" => "lab3-centralized-logging" }
  }
}

output {
  elasticsearch {
    hosts => ["http://elasticsearch:9200"]
    index => "lab3-logs-%{+YYYY.MM.dd}"
  }
}
```

## Verification Commands & KQL Queries

```powershell
docker compose up -d --build
Invoke-WebRequest http://localhost:8080/api/log-demo
```

- **Kibana Data View:** `lab3-logs-*`
- **KQL Filter:** `app_event.event : "lab_log_demo"`
- **Observed Result:** 38 hits indexed with normalized `@timestamp`, `app_event.service: "demo-app"`, `app_event.level: "INFO"`, `pipeline: "lab3-centralized-logging"`, and container metadata.
