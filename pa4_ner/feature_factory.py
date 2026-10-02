#!/usr/bin/env python3
"""PA4 — Nhận diện tên người bằng MEMM: FEATURE ENGINEERING.

    Đề gốc: Other/Assignment/Week 4/Assignment Details.htm
    Bài giảng: [4-1] MaxEnt classifiers, [4-2] NER và MaxEnt Sequence Models
    Đọc: J+M chương 6 (tr.193-207), chương 22 (tr.725-734)

⚠️ ĐÂY KHÔNG PHẢI BÀI CÀI THUẬT TOÁN.

Toàn bộ máy móc (MaxEnt, Viterbi, huấn luyện) đã có sẵn trong maxent.py và
memm.py. Đề bài nói nguyên văn: "chúng tôi đã để lại bộ feature nghèo nàn
một cách thảm hại. Việc của bạn là sửa code sinh feature."

Đây là bài học về **feature engineering** — thứ mà đề gọi là "vừa là nghệ
thuật vừa là khoa học".

RÀNG BUỘC CỦA ĐỀ (đọc kỹ):
  ✅ Được nhìn MỌI từ trong câu và vị trí tương đối của chúng
     (chúng đều được quan sát, không phải biến ẩn)
  ❌ KHÔNG được nhìn nhãn nào khác ngoài `previousLabel`

CÁCH FEATURE HOẠT ĐỘNG:
  Mỗi feature là một CHUỖI — chính là ID của nó. Với mỗi tên feature, hệ
  thống học HAI trọng số: một cho label=PERSON, một cho label=O. Bạn chỉ
  cần trả về tên; phần nhân với nhãn hệ thống tự lo.

  Ví dụ đề bài đưa: feature "word=Oakland" sẽ sinh ra hai hàm
      f1 = "từ hiện tại là 'Oakland' VÀ nhãn là PERSON"  -> trọng số thấp
      f2 = "từ hiện tại là 'Oakland' VÀ nhãn là O"       -> trọng số cao

  Tên đặt tuỳ ý, miễn DUY NHẤT. "case=Title" hay "Titlecase" đều được.
"""

from __future__ import annotations


class FeatureFactory:
    """Sinh feature cho một vị trí trong câu."""

    def compute_features(self, words: list[str], previous_label: str, position: int) -> list[str]:
        """Trả về danh sách tên feature cho token tại `position`.

        Args:
            words:          toàn bộ token của câu (bạn được nhìn tất cả)
            previous_label: nhãn của token TRƯỚC ĐÓ ('PERSON' hoặc 'O')
            position:       chỉ số token đang xét

        Returns:
            List tên feature. Biểu diễn thưa: có trong list = true.
        """
        features: list[str] = []
        current_word = words[position]

        # ================= BASELINE (đề cho sẵn) =========================
        features.append("word=" + current_word)
        features.append("prevLabel=" + previous_label)
        features.append("word=" + current_word + ", prevLabel=" + previous_label)

        # ================= TODO: PHẦN CỦA BẠN ============================
        #
        # Thêm từng NHÓM một, đo F1 sau mỗi nhóm, ghi vào NOTES.md.
        # Đừng nhồi hết cùng lúc — bạn sẽ không biết cái nào có tác dụng.
        #
        # --- NHÓM 1: Orthographic (thông tin hình thái chữ viết) ---------
        # Đây là nhóm mạnh nhất cho tên người và cũng dễ nhất.
        #
        #   if current_word[0].isupper():
        #       features.append("case=Title")
        #   if current_word.isupper():
        #       features.append("case=ALLCAP")
        #   if current_word.islower():
        #       features.append("case=lower")
        #   if any(c.isdigit() for c in current_word):
        #       features.append("hasDigit")
        #   if "-" in current_word:
        #       features.append("hasHyphen")
        #
        # Vì sao nó giúp: gặp từ LẠ trong test set, nếu biết nó viết hoa
        # chữ đầu thì đó đã là bằng chứng mạnh — đúng như đề giải thích.
        #
        # --- NHÓM 2: Affix (tiền tố / hậu tố) ---------------------------
        # Giúp khái quát hoá sang từ chưa gặp.
        #
        #   for n in (2, 3, 4):
        #       if len(current_word) >= n:
        #           features.append(f"prefix{n}=" + current_word[:n])
        #           features.append(f"suffix{n}=" + current_word[-n:])
        #
        # --- NHÓM 3: Ngữ cảnh (từ xung quanh) ---------------------------
        # Đề khuyến nghị rõ "the surrounding words".
        #
        #   prev_word = words[position - 1] if position > 0 else "<START>"
        #   next_word = words[position + 1] if position + 1 < len(words) else "<END>"
        #   features.append("prevWord=" + prev_word)
        #   features.append("nextWord=" + next_word)
        #   features.append("prevWord=" + prev_word + ", word=" + current_word)
        #
        # Tín hiệu mạnh: "Mr.", "Dr.", "said", "Mrs." đứng trước tên người.
        #
        # --- NHÓM 4: Word shape ------------------------------------------
        # Trừu tượng hoá chuỗi ký tự: "Jenny" -> "Xxxxx" -> rút gọn "Xx"
        #
        #   shape = "".join("X" if c.isupper() else "x" if c.islower()
        #                   else "d" if c.isdigit() else c for c in current_word)
        #   features.append("shape=" + shape)
        #   short = re.sub(r"(.)\1+", r"\1", shape)   # Xxxxx -> Xx
        #   features.append("shortShape=" + short)
        #
        # --- NHÓM 5: Gazetteer -------------------------------------------
        # Đề khuyến nghị "gazeteers". Danh sách tên người phổ biến.
        #
        #   if current_word.lower() in FIRST_NAMES:
        #       features.append("inFirstNameList")
        #   if current_word.lower() in LAST_NAMES:
        #       features.append("inLastNameList")
        #
        # --- NHÓM 6: Kết hợp với previousLabel ---------------------------
        # Đây là chỗ tính chất SEQUENCE phát huy tác dụng: tên đệm/họ
        # thường theo sau một PERSON khác.
        #
        #   features.append("case=Title, prevLabel=" + previous_label)
        #
        # --- Vượt ra ngoài gợi ý -----------------------------------------
        # Đề khuyến khích "nghĩ xa hơn những gợi ý này". Vài ý:
        #   - vị trí trong câu (từ đầu câu luôn viết hoa — cần thận trọng!)
        #   - từ hiện tại có xuất hiện viết thường ở chỗ khác trong corpus?
        #   - cụm 2 từ liền kề cùng viết hoa
        #   - từ đứng trước là danh xưng (Mr/Mrs/Dr/President/Senator...)

        return features


# Gazetteer — bạn có thể mở rộng. Nguồn miễn phí: danh sách tên của US Census.
FIRST_NAMES: set[str] = set()
LAST_NAMES: set[str] = set()


def load_gazetteer(path: str) -> set[str]:
    """Đọc file danh sách tên, mỗi dòng một tên."""
    from pathlib import Path

    p = Path(path)
    if not p.exists():
        return set()
    return {
        line.strip().lower()
        for line in p.read_text(encoding="utf-8", errors="ignore").splitlines()
        if line.strip()
    }
