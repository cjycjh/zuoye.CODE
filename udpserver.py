"""
GitHub仓库：https://github.com/cjycjh/zuoye.CODE
"""

import socket
import sys
import os
import base64

class UDPServer:
    def __init__(self, port=12000):
        """初始化UDP服务器
        参数:
            port: 服务器监听端口，默认12000
        """
        self.port = port
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)  # 创建UDP socket
        self.server_socket.bind(('', port))  # 绑定到所有网络接口的指定端口
        self.connections = {}  # 存储客户端连接状态字典
        self.received_dir = "received_files"  # 文件接收目录
        
        # 创建接收目录（如果不存在）
        if not os.path.exists(self.received_dir):
            os.makedirs(self.received_dir)

    def handle_handshake(self, data, client_addr):
        """处理TCP三次握手模拟
        参数:
            data: 接收到的数据
            client_addr: 客户端地址
        返回:
            bool: 握手是否完成
        """
        if data == b"SYN":
            # 第一次握手：收到客户端的SYN包
            print(f"收到来自 {client_addr} 的SYN")
            self.connections[client_addr] = {"state": "SYN_RECEIVED"}
            
            # 第二次握手：向客户端发送SYN-ACK
            self.server_socket.sendto(b"SYN-ACK", client_addr)
            print(f"向 {client_addr} 发送SYN-ACK")
            return False
            
        elif data == b"ACK" and client_addr in self.connections:
            # 第三次握手：收到客户端的ACK，连接建立完成
            self.connections[client_addr]["state"] = "ESTABLISHED"
            print(f"与 {client_addr} 连接建立成功")
            return True
            
        return False

    def handle_teardown(self, data, client_addr):
        """处理TCP四次挥手模拟
        参数:
            data: 接收到的数据
            client_addr: 客户端地址
        返回:
            bool: 挥手是否完成
        """
        if data == b"FIN":
            # 第一次挥手：收到客户端的FIN包
            print(f"收到来自 {client_addr} 的FIN")
            self.connections[client_addr]["state"] = "FIN_WAIT_1"
            
            # 第二次挥手：向客户端发送ACK确认
            self.server_socket.sendto(b"ACK", client_addr)
            print(f"向 {client_addr} 发送ACK")
            return False
        return False

    def handle_file_transfer(self, data, client_addr):
        """处理文件传输请求
        参数:
            data: 接收到的文件数据
            client_addr: 客户端地址
        返回:
            str: 处理结果消息
        """
        if data.startswith(b"FILE:"):
            try:
                # 解析文件传输消息：FILE:文件名:base64内容
                message = data.decode('utf-8')
                parts = message.split(":", 2)  # 分割成3部分
                if len(parts) == 3:
                    filename = parts[1]
                    encoded_content = parts[2]
                    
                    # 解码base64编码的文件内容
                    file_content = base64.b64decode(encoded_content)
                    
                    # 保存文件到接收目录
                    filepath = os.path.join(self.received_dir, filename)
                    with open(filepath, 'wb') as f:  # 二进制写入模式
                        f.write(file_content)
                    
                    response = f"文件 {filename} 接收成功，大小: {len(file_content)} 字节"
                    print(f"收到文件: {filename} ({len(file_content)} 字节)")
                    return response
            except Exception as e:
                return f"文件处理错误: {e}"
        return None

    def start_server(self):
        """启动UDP服务器主循环"""
        print(f"UDP服务器启动在端口 {self.port}")
        print("支持TCP连接模拟和文件传输")
        print("按 Ctrl+C 停止服务器\n")
        
        # 服务器主循环
        while True:
            try:
                # 接收数据（最大8192字节）
                data, client_addr = self.server_socket.recvfrom(8192)
                
                # 获取客户端当前连接状态
                conn_state = self.connections.get(client_addr, {}).get("state")
                
                # 处理连接建立握手
                if data in [b"SYN", b"ACK"]:
                    if self.handle_handshake(data, client_addr):
                        # 握手完成，发送就绪信号
                        self.server_socket.sendto(b"READY", client_addr)
                    continue
                
                # 处理连接释放挥手
                elif data == b"FIN":
                    if self.handle_teardown(data, client_addr):
                        continue
                
                # 处理已建立连接的数据传输
                elif conn_state == "ESTABLISHED":
                    # 尝试处理文件传输
                    file_response = self.handle_file_transfer(data, client_addr)
                    if file_response:
                        # 如果是文件，发送文件接收确认
                        self.server_socket.sendto(file_response.encode('utf-8'), client_addr)
                    else:
                        # 普通消息处理：回显大写版本
                        message = data.decode('utf-8')
                        print(f"收到来自 {client_addr} 的消息: {message}")
                        response = f"服务器收到: {message}"
                        self.server_socket.sendto(response.encode('utf-8'), client_addr)
                
                else:
                    # 连接未建立，发送错误信息
                    self.server_socket.sendto(b"ERROR: Connection not established", client_addr)
                    
            except KeyboardInterrupt:
                # 捕获Ctrl+C信号，优雅关闭服务器
                print("\n服务器关闭")
                break
            except Exception as e:
                # 处理其他异常
                print(f"错误: {e}")

def main():
    """主函数：启动UDP服务器"""
    port = 12000
    if len(sys.argv) > 1:
        port = int(sys.argv[1])
    
    # 创建服务器实例并启动
    server = UDPServer(port)
    server.start_server()

if __name__ == "__main__":
    main()