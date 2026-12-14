import asyncio
import os

from fastmcp import Client

from mcp_server import mcp


async def main():
    if not os.getenv("LOGINTRACE_LOG_URI"):
        raise SystemExit("Set LOGINTRACE_LOG_URI to the Cloud Storage log file.")

    async with Client(mcp) as client:
        for name in ("summarize_auth_log", "find_suspicious_logins"):
            result = await client.call_tool(name, {})
            if result.is_error:
                raise RuntimeError(f"{name} failed: {result.content}")

            print(f"\n{name}")
            for item in result.content:
                if hasattr(item, "text"):
                    print(item.text)


if __name__ == "__main__":
    asyncio.run(main())
