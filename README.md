# GSO Benchmark Docker API

## 构建 Docker 容器

1. 确保已安装 Docker 并启动 Docker 服务。
2. 在项目根目录下运行以下命令构建 Docker 镜像：
   ```bash
   docker build -t gso_harness_api -f harness_api/Dockerfile .
   ```

3. 构建完成后，可以通过以下命令运行容器：
   ```bash
   docker run -p 8000:8000 gso_harness_api
   ```

## 使用说明

1. 容器运行后，API 服务将在 `8000` 端口启动。
2. 您可以通过以下方式测试 API 是否正常工作：
   ```bash
   curl http://localhost:8000
   ```

3. 如需停止容器，请使用：
   ```bash
   docker stop <container_id>
   ```

4. 如需查看运行中的容器：
   ```bash
   docker ps
   ```
