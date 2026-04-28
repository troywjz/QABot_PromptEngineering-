"""测试服务器是否正常启动并能响应请求"""
import subprocess
import time
import sys
import httpx
import signal

def main():
    # 启动服务器作为子进程
    server_process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "src.main:app", "--host", "127.0.0.1", "--port", "8000"],
        cwd="D:\\code\\QABot_PromptEngineering",
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )

    max_wait = 15  # 最多等待15秒
    server_ready = False

    try:
        # 等待服务器启动
        for i in range(max_wait):
            try:
                response = httpx.get("http://127.0.0.1:8000/api/health", timeout=2.0)
                if response.status_code == 200:
                    server_ready = True
                    break
            except:
                pass
            time.sleep(1)

        if not server_ready:
            print("ERROR: Server failed to start within timeout")
            return 1

        # 发送测试请求
        test_question = "什么是牛顿第一定律？"
        response = httpx.post(
            "http://127.0.0.1:8000/api/chat",
            json={"question": test_question},
            timeout=30.0
        )

        if response.status_code == 200:
            data = response.json()
            if data.get("code") == 0 and data.get("data"):
                print("SUCCESS: Server responded correctly")
                return 0
            else:
                print(f"ERROR: Unexpected response: {data}")
                return 1
        else:
            print(f"ERROR: HTTP {response.status_code}")
            return 1

    except Exception as e:
        print(f"ERROR: {str(e)}")
        return 1
    finally:
        # 关闭服务器
        server_process.terminate()
        try:
            server_process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server_process.kill()

if __name__ == "__main__":
    sys.exit(main())
