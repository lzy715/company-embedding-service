# company-embedding-service

一个用于企业名称 embedding / similarity 验证的 Python 服务，可本地运行，也可本地构建镜像后部署。

## 当前模式
当前已切换为 **真实 embedding 本地缓存模式**：
- 服务骨架为 FastAPI
- embedding 模型使用本机已缓存的 `BAAI/bge-m3`
- 通过本地 snapshot 路径加载，避免公网下载超时
- 当前已验证 `/health` 与 `/similarity` 可正常返回

## 当前能力
- `GET /health`：健康检查
- `POST /embed`：返回真实向量
- `POST /similarity`：返回真实相似度排序
- 内置基础企业名称标准化逻辑

## 已验证的本地可用环境
- Python：`3.9`
- `sentence-transformers==2.7.0`
- `transformers<4.51`
- `numpy<2`
- 模型：`BAAI/bge-m3`

## 关键说明
当前版本依赖：
- Python 虚拟环境中的 `sentence-transformers / transformers / torch`
- 本地 HuggingFace 缓存的 `bge-m3` 模型

服务默认读取环境变量：
- `EMBEDDING_MODEL_PATH`：模型实际加载路径

如果未显式传入，代码会回退到当前用户目录下的默认 HuggingFace 缓存路径。因此：
- **本地开发** 可以直接利用已有缓存
- **服务器 / 容器部署** 建议显式配置 `EMBEDDING_MODEL_PATH`

### 为什么要锁版本
这次本地排障已经确认：

1. 如果缺少 `sentence-transformers / transformers / torch`，服务会直接启动失败
2. 如果装到 `numpy 2.x`，会与当前 `torch` / 相关二进制依赖出现兼容性问题

因此当前建议固定：
- `sentence-transformers==2.7.0`
- `transformers<4.51`
- `numpy<2`

如果后续迁移到容器云，需要同步处理：
- Python 运行时依赖
- 模型缓存或模型挂载路径
- 首次模型加载的预热策略

后续你可以再替换为：
- `m3e-base`
- `bge-base-zh`
- 其他适合中文检索的模型

## 本地启动
```bash
cd company-embedding-service
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export EMBEDDING_MODEL_PATH=/path/to/your/bge-m3-snapshot
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

访问：
- `http://127.0.0.1:8000/health`
- `http://127.0.0.1:8000/docs`

## 本地验证
### health
```bash
curl http://127.0.0.1:8000/health
```

### similarity
```bash
curl -X POST http://127.0.0.1:8000/similarity \
  -H 'Content-Type: application/json' \
  -d '{"query": "深圳市腾讯计算机系统有限公司", "candidates": ["腾讯计算机", "北京百度网讯科技有限公司", "深圳腾讯科技"]}'
```

## 本地构建镜像
```bash
cd company-embedding-service
docker build -t company-embedding-service:0.1.0 .
```

## 本地运行镜像
```bash
docker run --rm -p 8000:8000 \
  -e EMBEDDING_MODEL_PATH=/models/bge-m3 \
  company-embedding-service:0.1.0
```

## 使用 docker compose
```bash
docker compose up --build
```

## 接口示例
### embed
```bash
curl -X POST http://127.0.0.1:8000/embed \
  -H 'Content-Type: application/json' \
  -d '{"texts": ["深圳市腾讯计算机系统有限公司", "腾讯计算机"]}'
```

### similarity
```bash
curl -X POST http://127.0.0.1:8000/similarity \
  -H 'Content-Type: application/json' \
  -d '{"query": "深圳市腾讯计算机系统有限公司", "candidates": ["腾讯计算机", "北京百度网讯科技有限公司"]}'
```

## 后续建议
1. 增加 `/rerank` 接口，直接支持 query + 候选对象列表
2. 增加批量接口，便于离线向量化
3. 增加模型预热与启动日志
4. 增加企业名称更完整的标准化规则
5. 增加容器云部署配置
