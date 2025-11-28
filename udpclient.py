"""
GitHub仓库：https://github.com/cjycjh/zuoye.CODE
"""

import socket
import sys
import os
import base64

class UDPClient:
    def __init__(self, server_ip='127.0.0.1', server_port=12000):
        """初始化UDP客户端
        参数:
            server_ip: 服务器IP地址，默认本地回环地址
            server_port: 服务器端口号，默认12000
        """
        self.server_addr = (server_ip, server_port)  # 服务器地址元组
        self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)  # 创建UDP socket
        self.client_socket.settimeout(5.0)  # 设置超时时间为5秒
        self.connected = False  # 连接状态标志

    def establish_connection(self):
        """模拟TCP三次握手建立连接
        返回:
            bool: 连接是否建立成功
        """
        print("开始建立连接...")
        try:
            # 第一次握手：客户端发送SYN包
            self.client_socket.sendto(b"SYN", self.server_addr)
            print("发送SYN")
            
            # 第二次握手：等待服务器回复SYN-ACK
            data, _ = self.client_socket.recvfrom(1024)
            if data == b"SYN-ACK":
                print("收到SYN-ACK")
                
                # 第三次握手：客户端发送ACK确认
                self.client_socket.sendto(b"ACK", self.server_addr)
                print("发送ACK")
                
                # 等待服务器就绪信号
                data, _ = self.client_socket.recvfrom(1024)
                if data == b"READY":
                    self.connected = True
                    print("连接建立成功")
                    return True
            return False
        except socket.timeout:
            print("连接超时")
            return False

    def release_connection(self):
        """模拟TCP四次挥手释放连接
        返回:
            bool: 连接是否成功释放
        """
        if not self.connected:
            return True
        print("开始释放连接...")
        try:
            # 第一次挥手：客户端发送FIN包
            self.client_socket.sendto(b"FIN", self.server_addr)
            print("发送FIN")
            
            # 第二次挥手：等待服务器的ACK确认
            data, _ = self.client_socket.recvfrom(1024)
            if data == b"ACK":
                print("收到ACK")
                self.connected = False
                print("连接释放完成")
                return True
            return False
        except socket.timeout:
            print("释放连接超时")
            return False

    def send_file(self, filename):
        """发送文件到服务器
        参数:
            filename: 要发送的文件路径
        返回:
            str: 服务器响应信息
        """
        if not self.connected:
            return "错误: 连接未建立"
        if not os.path.exists(filename):
            return f"错误: 文件 {filename} 不存在"
        
        try:
            # 以二进制模式读取文件内容
            with open(filename, 'rb') as f:
                file_content = f.read()
            
            # 使用base64编码文件内容，避免传输过程中的编码问题
            encoded_content = base64.b64encode(file_content).decode('ascii')
            safe_filename = os.path.basename(filename)  # 获取安全的文件名（去除路径）
            
            # 构造文件传输消息格式：FILE:文件名:base64编码内容
            message = f"FILE:{safe_filename}:{encoded_content}"
            
            # 发送文件数据
            self.client_socket.sendto(message.encode('utf-8'), self.server_addr)
            print("文件已发送，等待服务器回复...")
            
            # 等待服务器确认
            response, _ = self.client_socket.recvfrom(8192)
            return response.decode('utf-8')
            
        except Exception as e:
            return f"文件发送失败: {str(e)}"

    def send_message(self, message):
        """发送消息到服务器
        参数:
            message: 要发送的文本消息
        返回:
            str: 服务器响应信息
        """
        if not self.connected:
            return "错误: 连接未建立"
        try:
            # 发送文本消息
            self.client_socket.sendto(message.encode('utf-8'), self.server_addr)
            print("消息已发送，等待服务器回复...")
            
            # 等待服务器回应
            response, _ = self.client_socket.recvfrom(1024)
            return response.decode('utf-8')
            
        except Exception as e:
            return f"消息发送失败: {str(e)}"

    def close(self):
        """关闭客户端socket连接"""
        self.client_socket.close()

def main():
    """主函数：处理命令行参数并执行客户端程序"""
    if len(sys.argv) < 4:
        print("用法: python udpclient_final.py <server_ip> <server_port> <message_or_filename>")
        print("示例1 - 发送消息: python udpclient_final.py 127.0.0.1 12000 'Hello'")
        print("示例2 - 发送文件: python udpclient_final.py 127.0.0.1 12000 test.txt")
        return
    
    # 解析命令行参数
    server_ip = sys.argv[1]
    server_port = int(sys.argv[2])
    target = sys.argv[3]
    
    # 创建客户端实例
    client = UDPClient(server_ip, server_port)
    
    try:
        # 建立连接
        if not client.establish_connection():
            return
        
        # 根据输入判断是发送文件还是消息
        if os.path.exists(target):
            response = client.send_file(target)
        else:
            response = client.send_message(target)
        
        print(f"服务器回复: {response}")
        
        # 释放连接
        client.release_connection()
        
    except Exception as e:
        print(f"错误: {e}")
    finally:
        # 确保连接关闭
        client.close()

if __name__ == "__main__":
    main()