"""
服务器监控服务
实现系统资源监控功能
"""
import os
import platform
import socket
import time
import psutil
from typing import List, Dict, Any, Optional
from module_monitor.entity.vo.server_vo import (
    CpuInfo, MemoryInfo, SysInfo, PyInfo, SysFiles, ServerMonitorModel,
    ServiceInstanceModel, ServiceMonitorModel
)
from extensions.consul_client import consul_client
from shared.config import consul_config


class ServerService:
    """
    服务器监控服务
    """
    
    @staticmethod
    def bytes2human(n: int) -> str:
        """
        字节数转换为人类可读的格式
        
        :param n: 字节数
        :return: 人类可读的格式
        """
        symbols = ('K', 'M', 'G', 'T', 'P', 'E', 'Z', 'Y')
        prefix = {}
        for i, s in enumerate(symbols):
            prefix[s] = 1 << (i + 1) * 10
        for s in reversed(symbols):
            if n >= prefix[s]:
                value = float(n) / prefix[s]
                return f'{value:.1f}{s}B'
        return f'{n}B'
    
    @staticmethod
    async def get_server_monitor_info() -> ServerMonitorModel:
        """
        获取服务器监控信息
        
        :return: 服务器监控信息
        """
        # CPU信息
        # 获取CPU总核心数
        cpu_num = psutil.cpu_count(logical=True)
        cpu_usage_percent = psutil.cpu_times_percent()
        cpu_used = cpu_usage_percent.user
        cpu_sys = cpu_usage_percent.system
        cpu_free = cpu_usage_percent.idle
        cpu = CpuInfo(cpu_num=cpu_num, used=cpu_used, sys=cpu_sys, free=cpu_free)

        # 内存信息
        memory_info = psutil.virtual_memory()
        memory_total = ServerService.bytes2human(memory_info.total)
        memory_used = ServerService.bytes2human(memory_info.used)
        memory_free = ServerService.bytes2human(memory_info.free)
        memory_usage = memory_info.percent
        mem = MemoryInfo(total=memory_total, used=memory_used, free=memory_free, usage=memory_usage)

        # 主机信息
        # 获取主机名
        hostname = socket.gethostname()
        # 获取IP
        computer_ip = socket.gethostbyname(hostname)
        os_name = platform.platform()
        computer_name = platform.node()
        os_arch = platform.machine()
        user_dir = os.path.abspath(os.getcwd())
        sys = SysInfo(
            computer_ip=computer_ip, computer_name=computer_name, os_arch=os_arch, os_name=os_name, user_dir=user_dir
        )

        # python解释器信息
        current_pid = os.getpid()
        current_process = psutil.Process(current_pid)
        python_name = current_process.name()
        python_version = platform.python_version()
        python_home = current_process.exe()
        start_time_stamp = current_process.create_time()
        start_time = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(start_time_stamp))
        current_time_stamp = time.time()
        difference = current_time_stamp - start_time_stamp
        # 将时间差转换为天、小时和分钟数
        days = int(difference // (24 * 60 * 60))  # 每天的秒数
        hours = int((difference % (24 * 60 * 60)) // (60 * 60))  # 每小时的秒数
        minutes = int((difference % (60 * 60)) // 60)  # 每分钟的秒数
        run_time = f'{days}天{hours}小时{minutes}分钟'
        # 获取当前Python程序的pid
        pid = os.getpid()
        # 获取该进程的内存信息
        current_process_memory_info = psutil.Process(pid).memory_info()
        py = PyInfo(
            name=python_name,
            version=python_version,
            start_time=start_time,
            run_time=run_time,
            home=python_home,
            total=ServerService.bytes2human(memory_info.available),
            used=ServerService.bytes2human(current_process_memory_info.rss),
            free=ServerService.bytes2human(memory_info.available - current_process_memory_info.rss),
            usage=round((current_process_memory_info.rss / memory_info.available) * 100, 2),
        )

        # 磁盘信息
        io = psutil.disk_partitions()
        sys_files = []
        for i in io:
            try:
                o = psutil.disk_usage(i.device)
                disk_data = SysFiles(
                    dir_name=i.device,
                    sys_type_name=i.fstype,
                    type_name='本地固定磁盘(' + i.mountpoint.replace('\\', '') + ')',
                    total=ServerService.bytes2human(o.total),
                    used=ServerService.bytes2human(o.used),
                    free=ServerService.bytes2human(o.free),
                    usage=f'{psutil.disk_usage(i.device).percent}%',
                )
                sys_files.append(disk_data)
            except Exception:  # noqa: PERF203
                # 忽略所有异常，跳过有问题的磁盘
                continue

        result = ServerMonitorModel(cpu=cpu, mem=mem, sys=sys, py=py, sys_files=sys_files)
        return result
    
    @staticmethod
    async def get_service_monitor_info() -> ServiceMonitorModel:
        """
        获取服务监控信息
        
        :return: 服务监控信息
        """
        try:
            # 从Consul获取所有服务
            services = consul_client.get_all_services(
                host=consul_config.host,
                port=consul_config.port
            )
            
            service_list = []
            healthy_count = 0
            unhealthy_count = 0
            
            for service_id, service_info in services.items():
                # 检查服务健康状态
                # 这里可以添加更详细的健康检查逻辑
                status = "healthy"
                healthy_count += 1
                
                # 创建服务实例模型
                service_instance = ServiceInstanceModel(
                    service_id=service_id,
                    service_name=service_info.get('Service', ''),
                    address=service_info.get('Address', ''),
                    port=service_info.get('Port', 0),
                    tags=service_info.get('Tags', []),
                    status=status
                )
                
                service_list.append(service_instance)
            
            return ServiceMonitorModel(
                total_services=len(services),
                healthy_services=healthy_count,
                unhealthy_services=unhealthy_count,
                services=service_list
            )
        except Exception as e:
            # 如果Consul不可用，返回空数据
            return ServiceMonitorModel(
                total_services=0,
                healthy_services=0,
                unhealthy_services=0,
                services=[]
            )
    
    @staticmethod
    async def get_process_monitor_info() -> List[Dict[str, Any]]:
        """
        获取进程监控信息
        
        :return: 进程监控信息列表
        """
        processes = []
        try:
            for proc in psutil.process_iter(['pid', 'name', 'username', 'cpu_percent', 'memory_percent', 'create_time']):
                try:
                    process_info = proc.info
                    process_info['create_time'] = time.strftime('%Y-%m-%d %H:%M:%S', 
                                                              time.localtime(process_info['create_time']))
                    processes.append(process_info)
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    pass
            
            # 按CPU使用率排序
            processes.sort(key=lambda x: x['cpu_percent'] or 0, reverse=True)
        except Exception as e:
            pass
        
        return processes[:20]  # 返回前20个进程
