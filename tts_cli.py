import asyncio
import os
import argparse
import re
from typing import List
import edge_tts
from tqdm import tqdm
import subprocess

def split_text(text: str, max_length: int = 2000) -> List[str]:
    """
    将文本按照最大长度进行分段，尽量在标点符号处切割。
    """
    segments = []
    # 按照句子结束符分割，保留分隔符
    sentences = re.split(r'([。！？\n])', text)
    
    current_segment = ""
    for i in range(0, len(sentences), 2):
        sentence = sentences[i]
        punctuation = sentences[i+1] if i+1 < len(sentences) else ""
        full_sentence = sentence + punctuation
        
        if len(current_segment) + len(full_sentence) <= max_length:
            current_segment += full_sentence
        else:
            if current_segment:
                segments.append(current_segment.strip())
            
            # 如果单句就超过了最大长度，强制按长度截断
            if len(full_sentence) > max_length:
                for j in range(0, len(full_sentence), max_length):
                    segments.append(full_sentence[j:j+max_length].strip())
                current_segment = ""
            else:
                current_segment = full_sentence
                
    if current_segment:
        segments.append(current_segment.strip())
        
    return [s for s in segments if s]

async def text_to_speech(text: str, voice: str, output_path: str, rate: str, volume: str):
    """
    单段文本转语音
    """
    communicate = edge_tts.Communicate(text, voice, rate=rate, volume=volume)
    await communicate.save(output_path)

async def process_novel(input_file: str, output_file: str, voice: str, rate: str, volume: str):
    if not os.path.exists(input_file):
        print(f"错误: 找不到输入文件 {input_file}")
        return

    with open(input_file, 'r', encoding='utf-8') as f:
        text = f.read()

    print("正在进行文本分段...")
    segments = split_text(text)
    print(f"共分为 {len(segments)} 段")

    temp_dir = "temp_audio"
    os.makedirs(temp_dir, exist_ok=True)
    temp_files = []

    try:
        # 逐段转换
        for i, segment in enumerate(tqdm(segments, desc="正在转换语音")):
            temp_path = os.path.join(temp_dir, f"part_{i:04d}.mp3")
            await text_to_speech(segment, voice, temp_path, rate, volume)
            temp_files.append(temp_path)

        # 合并音频
        print("正在合并音频文件...")
        merge_audio(temp_files, output_file)
        print(f"转换完成！输出文件: {output_file}")

    finally:
        # 清理临时文件
        print("正在清理临时文件...")
        for f in temp_files:
            if os.path.exists(f):
                os.remove(f)
        if os.path.exists(temp_dir):
            if not os.listdir(temp_dir):
                os.rmdir(temp_dir)

def merge_audio(file_list: List[str], output_path: str):
    """
    使用 ffmpeg 合并音频文件
    """
    # 创建 concat 配置文件
    list_file = "file_list.txt"
    with open(list_file, 'w', encoding='utf-8') as f:
        for file_path in file_list:
            # ffmpeg concat 需要转义路径或使用绝对路径
            abs_path = os.path.abspath(file_path)
            f.write(f"file '{abs_path}'\n")

    try:
        # 使用 ffmpeg concat 协议进行无损合并
        cmd = [
            'ffmpeg', '-y', '-f', 'concat', '-safe', '0',
            '-i', list_file, '-c', 'copy', output_path
        ]
        subprocess.run(cmd, check=True, capture_output=True)
    except subprocess.CalledProcessError as e:
        print(f"合并音频失败: {e.stderr.decode()}")
    except FileNotFoundError:
        print("错误: 未找到 ffmpeg 命令。请先安装 ffmpeg (例如: brew install ffmpeg)")
    finally:
        if os.path.exists(list_file):
            os.remove(list_file)

async def list_voices():
    voices = await edge_tts.VoicesManager.create()
    # 筛选中文语音
    zh_voices = voices.find(Language="zh")
    print(f"{'Name':<40} {'Gender':<10} {'ShortName'}")
    print("-" * 70)
    for v in zh_voices:
        print(f"{v['FriendlyName']:<40} {v['Gender']:<10} {v['ShortName']}")

def main():
    parser = argparse.ArgumentParser(description="小说转语音工具 (Edge-TTS 版)")
    parser.add_argument("input", nargs='?', help="输入的 txt 文件路径")
    parser.add_argument("-o", "--output", default="output.mp3", help="输出的 mp3 文件路径 (默认: output.mp3)")
    parser.add_argument("-v", "--voice", default="zh-CN-YunxiNeural", help="语音角色 (默认: zh-CN-YunxiNeural)")
    parser.add_argument("-r", "--rate", default="+0%", help="语速，如 +10% 或 -10% (默认: +0%)")
    parser.add_argument("-vol", "--volume", default="+0%", help="音量，如 +10% 或 -10% (默认: +0%)")
    parser.add_argument("--list-voices", action="store_true", help="列出所有可用的中文语音角色")

    args = parser.parse_args()

    if args.list_voices:
        asyncio.run(list_voices())
        return

    if not args.input:
        parser.print_help()
        return

    asyncio.run(process_novel(args.input, args.output, args.voice, args.rate, args.volume))

if __name__ == "__main__":
    main()
