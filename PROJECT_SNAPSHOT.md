# 创界Nova 当前架构快照

## 1️⃣ 进程拓扑

启动入口.py
 └── Watchdog 进程（守护进程入口.py）
       ├── UI 进程（界面进程.py -> _ui_main）
       └── Sandbox 进程（沙盒运行进程.py -> _sandbox_main）

## 2️⃣ 进程通信

- UI 与 Sandbox 通过 multiprocessing.Queue 传递状态
- UI 通过 Pipe 向 Watchdog 发送 kill
- UI 通过 Pipe 向 Sandbox 发送 done
- Watchdog 监控子进程存活状态

## 3️⃣ UI 技术栈

- PySide6 (Qt6)
- QTimer 100ms 轮询 StateBus
- 不允许 UI 直接触碰 Worker

## 4️⃣ Sandbox

- 由 Watchdog 启动
- 执行任务后发送 done
- 不持有 UI 控制权

## 5️⃣ 存档逻辑

使用 .tmp 文件写入：
写入 tmp → os.replace(tmp, 正式文件)

## 6️⃣ 当前系统特征

- Watchdog 为父进程
- UI 与 Sandbox 为子进程
- Sandbox 完成后系统退出（当前行为）
- 未实现自动 Sandbox 重启