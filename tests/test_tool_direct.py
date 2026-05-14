import sys

sys.stdout.reconfigure(encoding='utf-8')

print("测试单独调用工具...", flush=True)

try:
    from apps.skills.registry import SkillRegistry
    
    print("获取工具...", flush=True)
    tools = SkillRegistry.get_all_tools()
    print(f"已加载 {len(tools)} 个工具", flush=True)
    
    for tool in tools:
        print(f"\n测试工具: {tool.name}")
        try:
            result = tool.invoke({})
            print(f"   结果: {result}")
        except Exception as e:
            print(f"   错误: {e}")
    
    print("\n测试完成!", flush=True)
    
except Exception as e:
    print(f"错误: {e}", flush=True)
    import traceback
    traceback.print_exc(file=sys.stdout)
