import asyncio
from aiofile import async_open
import os
from aiopath import AsyncPath
import logging
import argparse

logging.basicConfig(
    format="%(levelname)s %(message)s",
    level=logging.ERROR,
)
logger = logging.getLogger(__name__)


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=str, nargs="?", default="./from")
    parser.add_argument("destination", type=str, nargs="?", default="./to")
    return parser.parse_args()


async def copy_file(src_path, dest_path):
    try:
        os.makedirs(dest_path, exist_ok=True)
        async with async_open(src_path, "rb") as src_file:
            content = await src_file.read()
        async with async_open(dest_path / src_path.name, "wb") as dest_file:
            await dest_file.write(content)
    except Exception as e:
        logger.error(f"Failed to copy {src_path} to {dest_path}: {e}")


async def read_folder(source, destination):
    tasks = []
    for root, _, files in os.walk(source):
        for file in files:
            src_path = AsyncPath(root) / file
            file_extension = src_path.suffix.lstrip(".").lower()
            dest_path = AsyncPath(destination) / file_extension
            tasks.append(copy_file(src_path, dest_path))
    await asyncio.gather(*tasks)


async def main():
    args = parse_args()
    source = AsyncPath(args.source)
    destination = AsyncPath(args.destination)

    if not await source.is_dir():
        logger.error(f"Source folder does not exist: {source}")
        return

    await read_folder(source, destination)


if __name__ == "__main__":
    asyncio.run(main())