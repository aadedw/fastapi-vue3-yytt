import os
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
# from opentelemetry.exporter.jaeger.thrift import JaegerExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
from opentelemetry.instrumentation.redis import RedisInstrumentor
# from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
from opentelemetry.sdk.resources import SERVICE_NAME, Resource
from config.env import AppConfig


class TracingConfig:
    """
    OpenTelemetry追踪配置
    """
    
    @classmethod
    def init_tracing(cls, app=None):
        """
        初始化追踪器
        """
        try:
            # 检查是否启用追踪
            tracing_enabled = os.environ.get('TRACING_ENABLED', 'false').lower() == 'true'
            if not tracing_enabled:
                return
            
            # 创建资源
            resource = Resource(
                attributes={
                    SERVICE_NAME: AppConfig.app_name,
                    "environment": os.environ.get('APP_ENV', 'dev'),
                    "version": AppConfig.app_version
                }
            )
            
            # 创建追踪器提供器
            trace_provider = TracerProvider(resource=resource)
            trace.set_tracer_provider(trace_provider)
            
            # 创建简单的控制台导出器（如果需要）
            # 注释掉Jaeger导出器以避免导入错误
            # from opentelemetry.sdk.trace.export import ConsoleSpanExporter
            # span_processor = BatchSpanProcessor(ConsoleSpanExporter())
            # trace_provider.add_span_processor(span_processor)
            
            # 集成FastAPI
            if app:
                FastAPIInstrumentor.instrument_app(app)
            
            # 集成其他组件
            HTTPXClientInstrumentor().instrument()
            RedisInstrumentor().instrument()
            # SQLAlchemyInstrumentor().instrument()
            
            print(f"✅ OpenTelemetry追踪已启用，服务名称: {AppConfig.app_name}")
            
        except Exception as e:
            print(f"❌ 初始化OpenTelemetry追踪失败: {e}")
    
    @classmethod
    def shutdown_tracing(cls):
        """
        关闭追踪器
        """
        try:
            trace.get_tracer_provider().shutdown()
            print("✅ OpenTelemetry追踪已关闭")
        except Exception as e:
            print(f"❌ 关闭OpenTelemetry追踪失败: {e}")


# 获取追踪器
def get_tracer(name: str = __name__):
    """
    获取追踪器
    """
    return trace.get_tracer(name)
