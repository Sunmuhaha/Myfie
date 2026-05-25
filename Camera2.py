import cv2
#pip install opencv-python
import numpy as np
#pip install numpy
import os

# สร้างตัวแปรสำหรับเก็บชื่อไฟล์ภาพ
filename = "screenshot.png"

# สร้างตัวแปรสำหรับเก็บขนาดของหน้าจอ
screen_width = 1920
screen_height = 1080

# สร้างตัวแปรสำหรับเก็บค่าความลึกสี
fourcc = cv2.VideoWriter_fourcc(*"XVID")

# สร้างวิดีโอไรเตอร์
out = cv2.VideoWriter("output.avi", fourcc, 5.0, (screen_width, screen_height))

# ดักกล้อง
while True:
    # หยิบภาพจากหน้าจอ
    img = cv2.cvtColor(np.array(cv2.imread(filename)), cv2.COLOR_RGB2BGR)

    # หยิบภาพจากกล้อง
    cap = cv2.VideoCapture(0)
    ret, frame = cap.read()

    # เช็คว่าได้ภาพจากกล้องหรือไม่
    if ret:
        # แสดงภาพจากกล้อง
        cv2.imshow("Camera", frame)

        # บันทึกภาพจากกล้อง
        out.write(frame)

        # หยิบคีย์จากผู้ใช้
        key = cv2.waitKey(1)

        # เช็คว่าคีย์เป็น 'q' หรือไม่
        if key == ord("q"):
            break

    # ปิดวิดีโอแคปเจอร์
    cap.release()

    # ปิดวิดีโอไรเตอร์
    out.release()

    # ทำลายหน้าต่าง
    cv2.destroyAllWindows()

    # ออกจากลูป
    break
