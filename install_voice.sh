#!/data/data/com.termux/files/usr/bin/bash

set -e

if [ -z "${PREFIX:-}" ] || [ ! -d "$PREFIX" ]; then
    echo "Bu o'rnatuvchi Termux uchun mo'ljallangan."
    exit 1
fi

WHISPER_DIR="$HOME/.local/share/jarvis/whisper.cpp"

echo "Kerakli Termux paketlari o'rnatilmoqda..."
pkg update -y
pkg install -y clang cmake git make curl ffmpeg

mkdir -p "$(dirname "$WHISPER_DIR")"
if [ ! -d "$WHISPER_DIR/.git" ]; then
    if [ -e "$WHISPER_DIR" ]; then
        echo "XATO: $WHISPER_DIR mavjud, lekin whisper.cpp Git papkasi emas."
        exit 1
    fi
    git clone --depth 1 https://github.com/ggml-org/whisper.cpp.git "$WHISPER_DIR"
fi

echo "Whisper transkripsiya dasturi yig'ilmoqda..."
cmake -S "$WHISPER_DIR" -B "$WHISPER_DIR/build" -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=OFF
cmake --build "$WHISPER_DIR/build" --target whisper-cli --config Release -j 2

if [ ! -f "$WHISPER_DIR/models/ggml-small.bin" ]; then
    echo "O'zbek tilida aniqroq tanish uchun small model (taxminan 466 MB) yuklanmoqda..."
    sh "$WHISPER_DIR/models/download-ggml-model.sh" small
fi

echo ""
echo "Tayyor. Ovoz small model bilan telefonda, tashqi STT xizmatiga ulanmasdan ishlaydi."
