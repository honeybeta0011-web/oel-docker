{
  echo ""
  echo "## Running containers"
  echo ""
  echo '```bash'
  echo '$ docker ps'
  docker ps --format "table {{.ID}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}\t{{.Names}}"
  echo '```'
} >> README.md
## Running containers

```bash
$ docker ps
CONTAINER ID   IMAGE                 STATUS                    PORTS                                     NAMES
034dcfa898a5   oel-frontend:latest   Up 10 minutes             0.0.0.0:8080->80/tcp, [::]:8080->80/tcp   oel-docker-frontend-1
4763a1be7b10   oel-backend:latest    Up 10 minutes                                                       oel-docker-backend-1
d225fef432dd   mysql:8.0             Up 11 minutes (healthy)   3306/tcp, 33060/tcp                       oel-docker-db-1
```
