from http.server import BaseHTTPRequestHandler
import json
import cgi
import tempfile
import os
import sys

# 添加 Python 文件路径
sys.path.append('/var/task/utils')

try:
    from utils.run_analysis import analyze_spike_pdb

    IMPORT_SUCCESS = True
except ImportError as e:
    IMPORT_SUCCESS = False
    ERROR_MESSAGE = str(e)


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        # 设置 CORS 头
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('Content-type', 'application/json')
        self.end_headers()

        # 处理 OPTIONS 请求（CORS 预检）
        if self.command == 'OPTIONS':
            return

        # 检查导入是否成功
        if not IMPORT_SUCCESS:
            response = {
                'error': f'导入模块失败: {ERROR_MESSAGE}',
                'success': False
            }
            self.wfile.write(json.dumps(response).encode())
            return

        try:
            # 解析 multipart/form-data
            content_type = self.headers.get('content-type')
            if not content_type or 'multipart/form-data' not in content_type:
                response = {
                    'error': '无效的内容类型，必须是 multipart/form-data',
                    'success': False
                }
                self.wfile.write(json.dumps(response).encode())
                return

            # 解析表单数据
            form = cgi.FieldStorage(
                fp=self.rfile,
                headers=self.headers,
                environ={'REQUEST_METHOD': 'POST',
                         'CONTENT_TYPE': content_type}
            )

            # 获取上传的文件
            file_item = form.getfirst('pdb')
            if not file_item or not hasattr(file_item, 'filename'):
                response = {
                    'error': '未找到上传的PDB文件',
                    'success': False
                }
                self.wfile.write(json.dumps(response).encode())
                return

            # 创建临时文件
            with tempfile.NamedTemporaryFile(suffix='.pdb', delete=False) as tmp:
                tmp.write(file_item.file.read())
                tmp_path = tmp.name

            try:
                # 运行分析
                print(f"开始分析文件: {tmp_path}")

                # 创建临时输出目录
                with tempfile.TemporaryDirectory() as output_dir:
                    # 调用分析函数
                    results = analyze_spike_pdb(tmp_path, output_dir)

                    if not results:
                        response = {
                            'error': '分析失败，无法生成结果',
                            'success': False
                        }
                        self.wfile.write(json.dumps(response).encode())
                        return

                    # 读取生成的报告文件
                    report_path = results['report_file']
                    with open(report_path, 'r', encoding='utf-8') as f:
                        report_html = f.read()

                    # 查找文本摘要文件
                    text_summary = ""
                    for file in os.listdir(output_dir):
                        if file.startswith('summary_'):
                            with open(os.path.join(output_dir, file), 'r', encoding='utf-8') as f:
                                text_summary = f.read()
                            break

                    # 准备响应数据
                    response = {
                        'success': True,
                        'pdb_file': file_item.filename,
                        'risk_assessment': results['risk_assessment'],
                        'report_html': report_html,
                        'text_summary': text_summary,
                        'analysis_time': '2024-01-01 12:00:00'  # 实际应该从结果中获取
                    }

                    self.wfile.write(json.dumps(response, default=str).encode())

            finally:
                # 清理临时文件
                if os.path.exists(tmp_path):
                    os.unlink(tmp_path)

        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            print(f"分析错误: {error_details}")

            response = {
                'error': f'分析过程中发生错误: {str(e)}',
                'success': False,
                'details': error_details
            }
            self.wfile.write(json.dumps(response).encode())

    def do_OPTIONS(self):
        # 处理 CORS 预检请求
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('Content-type', 'application/json')
        self.end_headers()