import asyncio

from dotenv import load_dotenv


async def main() -> None:
    load_dotenv()


if __name__ == "__main__":
    asyncio.run(main())
