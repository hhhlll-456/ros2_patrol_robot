import espeakng
from autopatrol_interfaces.srv import SpeachText
import rclpy
from rclpy.node import Node


class Speaker(Node):

    def __init__(self, node_name):
        super().__init__(node_name)
        self.speech_service = self.create_service(
            SpeachText, 'speech_text', self.speak_text_callback
        )
        self.speaker = espeakng.Speaker()
        # 1. 明确指定普通话 (zh-cmn) 或 粤语 (zh-yue)
        self.speaker.voice = 'zh-cmn'  # 比单独的 'zh' 稍微标准一点

        # 2. 适当降低语速（默认语速较快，减慢语速能听得更清楚）
        self.speaker.wpm = 130  # 默认一般在 160-170 左右，建议设为 120-140

        # 3. 调整音调 (0 - 99，默认 50)
        self.speaker.pitch = 50

    def speak_text_callback(self, request, response):
        self.get_logger().info('正在朗读 %s' % request.text)
        self.speaker.say(request.text)
        self.speaker.wait()
        response.result = True
        return response


def main(args=None):
    rclpy.init(args=args)
    node = Speaker('speaker')
    rclpy.spin(node)
    rclpy.shutdown()
