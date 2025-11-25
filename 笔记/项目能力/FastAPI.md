# FastAPI
## 引言：为什么选择FastAPI
在Python Web开发的激烈竞争中，FastAPI正以3倍于Flask的性能和200%的开发效率提升，重新定义现代API开发标准。
### 开发者都在转向FastAPI的原因
#### 性能：异步IO驱动的极致速度
- 在TechEmpower基准测试中，FastAPI达到**35,000+ RPS**（每秒请求数）
- 比Flask快3-5倍，接近Node.js和Go的性能水平
- 为什么重要？当你的API需要处理10,000+并发用户时，FastAPI能显著降低服务器成本

#### 类型安全：减少40%的开发错误

```python
# Flask中需要手动验证
def create_item():
    data = request.json
    if 'name' not in data or 'price' not in data:
        return {"error": "Missing fields"}, 400

# FastAPI自动验证
class Item(BaseModel):
    name: str
    price: float

@app.post("/items/")
async def create_item(item: Item):
    return item  # 422错误自动处理，无需额外代码
```

#### 自动文档生成：高度提升开发速度
- 无需额外配置，访问`/docs`立即生成交互式API文档
- 与Swagger UI无缝集成，支持直接测试API
- 为什么重要？节省50%以上的文档编写时间，让团队聚焦核心功能

### FastAPI vs Django/Flask：场景化对比

| 场景                | Django             | Flask               | **FastAPI**          |
|---------------------|--------------------|---------------------|----------------------|
| **快速构建API**     | 需额外配置DRF      | 需手动添加REST扩展  | **开箱即用**         |
| **类型安全**        |  手动验证        |  手动验证         | ** Pydantic自动验证** |
| **文档生成**        |  需第三方工具    |  需Flask-RESTX    | **自动交互式文档**  |
| **高并发处理**      |  同步模式        |  同步模式         | **原生异步支持**    |
| **开发速度**        | 中等               | 快                  | ** 极快（200-300%提升）** |

### 现在是学习FastAPI的最佳时机

1. **云原生时代需求**：微服务架构需要高性能、低延迟的API
2. **Python异步生态成熟**：Python 3.10+对async/await的优化
3. **行业巨头采用**：Uber、Microsoft、Netflix已将其作为API层首选

FastAPI不是简单的框架升级，而是一场**开发体验的范式转变**。它让API开发从"需要大量配置"变为"开箱即用"，从"容易出错"变为"类型安全"，从"文档缺失"变为"自动生成"。

在接下来的章节中，你将亲手体验这种转变——只需3行代码，就能创建一个高性能、类型安全、自带交互式文档的API。这不再是未来，而是现在。

## 一、了解FastAPI
FastAPI是一个现代、快速（高性能）的Web框架，用于构建API。它基于Python 3.6+的类型提示特性，利用Starlette和Pydantic实现了高性能和开发效率的提升。

## 二、环境配置与安装
### 环境准备
FastAPI 要求 Python >= 3.7,建议先检查版本
```bash
python --version
```
### 安装FastAPI 与 Uvicorn
除了安装FastAPI以外,Uvicorn 是 FastAPI 推荐的高性能 ASGI 服务器。FastAPI的启动依赖于Uvicorn，所以我们还需要安装Uvicorn。
```bash
pip install fastapi
pip install "uvicorn[standard]"
```

## 三、第一个FastAPI应用
### FastAPI 示例
创建一个main.py文件
同步版本:使用def，定义的是同步函数（Synchronous）
```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def read_root():
    return {"message": "Hello, FastAPI!"}

@app.get("/items/{item_id}")
def read_item(item_id: int, q: str = None):
    return {"item_id": item_id, "q": q}
```
异步版本:使用async def，定义的是异步函数（Asynchronous）
```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Hello FastAPI!"}

@app.get("/items/{item_id}")
async def read_item(item_id: int, q: str = None):
    return {"item_id": item_id, "q": q}
```
### 运行项目
```bash
uvicorn main:app --reload
```
uvicorn main:app 命令解释:
- main: main.py 文件
- app: app = FastAPI()语句创建的app对象
- reload: 在代码改变后重启服务器，建议在开发的时候使用

对应地址：
接口地址：http://127.0.0.1:8000
Swagger UI：http://127.0.0.1:8000/docs
Redoc 文档：http://127.0.0.1:8000/redoc

### 为什么FastAPI会有两种写法（同步和异步）？
有的小伙伴可能这时候就迷糊了,怎么还有两个版本?
首先,如果你打算直接运行,先看运行结果的话,请使用异步版本。
其实,FastAPI提供同步和异步两种写法，这源于框架设计哲学和实际应用场景的综合考量。原因如下:
1. 历史兼容性:FastAPI在设计时考虑了Python生态的演进，允许开发者在不重写现有代码的情况下使用FastAPI。
2. 渐进式采用:新接触FastAPI的开发者可以先用同步写法上手，再逐步过渡到异步写法。

但是FastAPI框架属于异步（asgi）框架，所以能用异步尽量用异步。

### 总结:
FastAPI提供两种写法，不是因为框架设计缺陷，而是为了平衡兼容性与性能。从长远来看，在现代Web开发中，异步写法是最佳实践，尤其是在处理I/O密集型任务时。

## 四、核心功能详解
### 1. 异步编程与性能深度解析
我们在上面示例了同步和异步的两种编程方式,现在我们来详细讲解他们的基础概念。

#### 同步编程
特点：单线程,代码按顺序执行，每一步必须等待前一步完成。
执行流程:线程发起I/O → 阻塞等待 → I/O完成 → 继续执行
```python
def get_data():
    data = db.query("SELECT * FROM TABLE")  # 阻塞等待查询完成
    processed = process_data(data)
    return processed
```

#### 异步编程
特点:单线程，通过事件循环管理任务,遇到I/O操作时挂起当前任务，让出CPU给其他任务。
执行流程:线程发起I/O → 注册回调 → 执行其他任务 → I/O完成 → 触发回调
```python
async def get_data():
    data = await db.query("SELECT * FROM TABLE")  # 挂起等待查询
    processed = process_data(data)
    return processed
```

在传统同步编程中，一个耗时的 I/O 操作（如网络请求、文件读取）会阻塞整个线程，导致 CPU 空闲等待。而用异步编程，这些请求可以'并行'发起，总耗时大幅降低。因此相较于同步编程,异步编程的CPU利用率很高,能更加高效的完成任务。

### 2. Pydantic模型与类型安全（FastAPI的杀手级功能）
Pydantic 是一个用于数据验证和序列化的 Python 模型库。
它在 FastAPI 中广泛使用，用于定义请求体、响应体和其他数据模型，提供了强大的类型检查和自动文档生成功能。

#### 基础使用
Pydantic 通过类型注解实现数据验证，所有模型需继承 BaseModel。验证在模型实例化时自动触发，失败时抛出 ValidationError。

#### 2.1 定义 Pydantic 模型(Pydantic 2.x为主流)
使用 Pydantic 定义模型，只需创建一个继承自 pydantic.BaseModel 的类，并在其中定义字段。
```python`
from pydantic import BaseModel, Field

class Item(BaseModel):
    id: int = Field(..., description="唯一标识")  # 必填字段
    name: str  # 自动类型检查必须为字符串
    price: float = Field(0.0, gt=0)  # 价格(约束)必须 > 0
# 验证示例
item = Item(id=1, name="Laptop", price=1999.99)  # 通过
# item = Item(id=2, name="Phone", price=-10)    # 触发 ValidationError: price > 0
```

#### 2.2 数据验证在 FastAPI 中的应用
在 FastAPI 中，可以将 Pydantic 模型用作请求体（Request Body），以自动验证和解析客户端发送的数据,无需手动验证。当创建模型实例时，输入数据会自动根据定义的类型进行验证和转换。如果验证失败，Pydantic 会抛出详细的 ValidationError 异常。
```python`
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class CreateItem(BaseModel):
    name: str
    price: float

@app.post("/items/")
async def create_item(item: CreateItem):  # item 自动验证
    return {"item": item}  # 返回已验证的模型
```

### 3. 自动文档生成（Swagger UI & Redoc）
使用 Pydantic 模型的一个重要优势是，它能够自动为 FastAPI 生成交互式 API 文档。文档会包括模型的字段、类型、验证规则等信息，让开发者和 API 使用者能够清晰地了解如何正确使用 API。
FastAPI自动生成交互式API文档：
- Swagger UI：访问/docs路径获取交互式文档（默认路径，含交互式测试界面）
- ReDoc：访问/redoc路径获取另一种风格的文档（更简洁的文档风格）
- 基于OpenAPI标准（原Swagger规范）

### 4. 依赖注入系统（核心架构）
依赖注入（Dependency Injection，简称DI）是FastAPI的核心架构设计之一，它让代码更加模块化、可复用和可测试。依赖注入是一种设计模式，通过将组件所依赖的对象由外部传入，而不是在组件内部自行创建，从而实现代码解耦和复用。

#### 4.1 依赖注入原理
FastAPI的依赖注入系统工作流程：
1. 在路径操作函数中使用Depends声明依赖
2. FastAPI自动调用依赖函数/类
3. 获取依赖的返回值
4. 将结果注入到路径操作函数的参数中

#### 4.2 依赖注入的类型
- 函数依赖
- 依赖类
- 生成器依赖


### 5. 错误处理与自定义响应
FastAPI提供了强大的错误处理机制，可以优雅地处理异常并返回适当的HTTP响应。

#### 5.1 默认错误处理（404 示例)
FastAPI自动处理常见的错误情况，例如：
```python
from fastapi import FastAPI, HTTPException

app = FastAPI()

items = {"foo": "The Foo Wrestlers"}

@app.get("/items/{item_id}")
async def read_item(item_id: str):
    if item_id not in items:
        raise HTTPException(
            status_code=404, 
            detail="Item not found"
        )
    return {"item": items[item_id]}
```

#### 5.2 自定义错误响应头
可以为HTTP错误添加自定义响应头：
```python
@app.get("/items/{item_id}")
async def read_item(item_id: str):
    if item_id not in items:
        raise HTTPException(
            status_code=404,
            detail="Item not found",
            headers={"X-Error": "There goes my error"}
        )
    return {"item": items[item_id]}
```

#### 5.3 自定义异常处理器
可以创建全局异常处理器来处理特定异常：
```python
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

app = FastAPI()

class UnicornException(Exception):
    def __init__(self, name: str):
        self.name = name

@app.exception_handler(UnicornException)
async def unicorn_exception_handler(request: Request, exc: UnicornException):
    return JSONResponse(
        status_code=418,
        content={"message": f"Oops! {exc.name} did something. There goes a rainbow..."},
    )

@app.get("/unicorns/{name}")
async def read_unicorn(name: str):
    if name == "yolo":
        raise UnicornException(name=name)
    return {"unicorn_name": name}
```

#### 5.4 常见HTTP错误状态码


### 6. WebSockets支持（高级功能）
FastAPI原生支持WebSocket，为实时通信应用提供了强大支持。

#### 6.1  WebSocket基础用法
在FastAPI中，使用WebSocket对象来处理WebSocket连接：
```python
from fastapi import FastAPI, WebSocket

app = FastAPI()

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()  # 接受连接（必须在数据交换前调用）
    try:
        while True:
            data = await websocket.receive_text()  # 阻塞等待消息
            await websocket.send_text(f"Echo: {data}")
    except:  # 捕获异常避免死循环
        await websocket.close()
```

#### 6.2 WebSocket连接生命周期
WebSocket连接有明确的生命周期：
- 连接建立：客户端发起连接，服务器接受连接（await websocket.accept()）
- 数据交换：客户端和服务器通过receive_text()和send_text()进行双向通信
- 连接关闭：连接正常关闭或异常断开,使用await websocket.close()

提示:必须在 accept() 后使用 receive_text()，否则会因未握手导致错误。

## 实际应用场景
