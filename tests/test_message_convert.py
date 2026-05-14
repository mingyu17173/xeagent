import sys

sys.stdout.reconfigure(encoding='utf-8')

print("测试 HumanMessage 转换...", flush=True)

try:
    from langchain_core.messages import HumanMessage
    
    msg = HumanMessage(content="Hello")
    print(f"原始对象: {msg}", flush=True)
    
    # 测试 dict() 方法
    if hasattr(msg, 'dict'):
        dict_form = msg.dict()
        print(f"dict(): {dict_form}", flush=True)
    
    # 测试 to_dict() 方法
    if hasattr(msg, 'to_dict'):
        to_dict_form = msg.to_dict()
        print(f"to_dict(): {to_dict_form}", flush=True)
    
    print("\n成功!", flush=True)
    
except Exception as e:
    print(f"失败: {e}", flush=True)
    import traceback
    traceback.print_exc(file=sys.stdout)
