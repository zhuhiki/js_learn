import base64
import json
import random
import time
import cv2


import numpy as np
import requests

from PIL import Image, ImageDraw, ImageFont





class ImageMatcher(object):
    def __init__(self):
        """
        初始化图片匹配器
        """
        self.font_path = r'C:\Windows\Fonts\msyh.ttc'
        # 定义9个人格子位置信息
        self.grid_info = {
            1: {'center': (50, 50), 'x_range': (0, 100), 'y_range': (0, 100)},
            2: {'center': (150, 50), 'x_range': (100, 200), 'y_range': (0, 100)},
            3: {'center': (250, 50), 'x_range': (200, 300), 'y_range': (0, 100)},
            4: {'center': (50, 150), 'x_range': (0, 100), 'y_range': (100, 200)},
            5: {'center': (150, 150), 'x_range': (100, 200), 'y_range': (100, 200)},
            6: {'center': (250, 150), 'x_range': (200, 300), 'y_range': (100, 200)},
            7: {'center': (50, 250), 'x_range': (0, 100), 'y_range': (200, 300)},
            8: {'center': (150, 250), 'x_range': (100, 200), 'y_range': (200, 300)},
            9: {'center': (250, 250), 'x_range': (200, 300), 'y_range': (200, 300)},
        }
        self.s = requests.Session()

    def get_img(self):
        url = 'https://match.yuanrenxue.cn/api2/8'
        headers = {
            "accept": "application/json, text/javascript, */*; q=0.01",
            # "accept-encoding": "gzip, deflate, br",
            "accept-language": "zh-CN,zh;q=0.9",
            "cookie": "Hm_lvt_f80b2b389f44bbfb3bfe1704817d44e0=1788672761; HMACCOUNT=A35B15993DAC6AD7; sessionid=ppfzazeku5s0whod6a2dmxcguq6ot0e0; Hm_lvt_434c501fe98c1a8ec74b813751d4e3e3=1788752447; HMACCOUNT=3DAF346FD41F2174; Hm_lpvt_434c501fe98c1a8ec74b813751d4e3e3=1788752500; Hm_lpvt_f80b2b389f44bbfb3bfe1704817d44e0=1788755465",
            "referer": "https://match.yuanrenxue.cn/match/8",
            "sec-ch-ua": "\"Chromium\";v=\"94\", \"Google Chrome\";v=\"94\", \";Not A Brand\";v=\"99\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\"",
            "sec-fetch-dest": "empty",
            "sec-fetch-mode": "cors",
            "sec-fetch-site": "same-origin",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/94.0.4606.81 Safari/537.36",
            "x-requested-with": "XMLHttpRequest"
        }
        t = int(time.time() * 1000)
        params = {
            't': t
        }
        r = self.s.get(url, params=params, headers=headers)
        if r.status_code == 200:
            return r.json()
        else:
            time.sleep(5)
            print(r.status_code)
            print(r.text)

    def check_img(self, captcha_id, clicks):
        url = 'https://match.yuanrenxue.cn/api2/8'
        headers = {
            "accept": "application/json, text/javascript, */*; q=0.01",
            "accept-language": "zh-CN,zh;q=0.9",
            "content-length": "176",
            "content-type": "application/x-www-form-urlencoded; charset=UTF-8",
            "cookie": "Hm_lvt_f80b2b389f44bbfb3bfe1704817d44e0=1788672761; HMACCOUNT=A35B15993DAC6AD7; sessionid=ppfzazeku5s0whod6a2dmxcguq6ot0e0; Hm_lvt_434c501fe98c1a8ec74b813751d4e3e3=1788752447; HMACCOUNT=3DAF346FD41F2174; Hm_lpvt_434c501fe98c1a8ec74b813751d4e3e3=1788752500; Hm_lpvt_f80b2b389f44bbfb3bfe1704817d44e0=1788755465",
            "origin": "https://match.yuanrenxue.cn",
            "priority": "u=1, i",
            "referer": "https://match.yuanrenxue.cn/match/8",
            "sec-ch-ua": "\"Chromium\";v=\"146\", \"Not-A.Brand\";v=\"24\", \"Google Chrome\";v=\"146\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\"",
            "sec-fetch-dest": "empty",
            "sec-fetch-mode": "cors",
            "sec-fetch-site": "same-origin",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36",
            "x-requested-with": "XMLHttpRequest"
        }
        params = {
            'captcha_id': captcha_id,
            'clicks': json.dumps(clicks).replace(' ', '')
        }
        # params = """captcha_id=8572&clicks=%5B%7B%22x%22%3A41%2C%22y%22%3A227%7D%2C%7B%22x%22%3A77%2C%22y%22%3A159%7D%2C%7B%22x%22%3A151%2C%22y%22%3A159%7D%2C%7B%22x%22%3A147%2C%22y%22%3A218%7D%5D"""
        r = self.s.post(url, data=params, headers=headers)
        if r.status_code == 200:
            return r.json()
        else:
            time.sleep(5)
            print(r.status_code)
            print(r.text)

    def preprocess_image(self):
        """图片预处理：去除线条和噪点"""
        # 获取图片
        r = self.get_img()
        h = r['h']
        w = r['w']
        captcha_id = r['id']
        image = r['image']  # base64
        targets = r['targets']  # ["天", "玄", "阵", "日"]
        print(targets)
        # 去除base64前缀
        img = base64.b64decode(image.replace('data:image/webp;base64', ''))
        # 将字节流转为numpy数组
        np_arr = np.frombuffer(img, np.uint8)
        # 使用OpenCV解码webp图像
        img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        # # 转为灰度图
        # gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        # # step1：使用自适应阈值二值化
        # binary = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 11, 2)
        # # STEP2:去除垂直和水平线条
        # # 创建垂直和水平结构元素
        # vertical_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 3))
        # horizontal_kernel = cv2.getStructuringElement(cv2.MORPH_RECT,   (3, 1))
        # # 去除垂直线条
        # vertical_lines = cv2.morphologyEx(binary, cv2.MORPH_OPEN, vertical_kernel, iterations=1)
        # binary = cv2.subtract(binary, vertical_lines)
        # # 去除水平线条
        # horizontal_lines = cv2.morphologyEx(binary, cv2.MORPH_OPEN, horizontal_kernel, iterations=1)
        # binary = cv2.subtract(binary, horizontal_lines)
        # # step3  去除噪点：使用中值滤波去噪
        # denoised = cv2.medianBlur(binary, 3)
        # # step4:恢复文字形状
        # kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
        # cleaned = cv2.morphologyEx(denoised, cv2.MORPH_OPEN, kernel, iterations=1)
        # # 转换回彩色图
        # result = cv2.cvtColor(cleaned, cv2.COLOR_GRAY2BGR)
        return img, captcha_id, targets

    def split_image(self, img):
        """将300x300图片切割成9个100x100的格子"""
        grid_images = {}
        for grid_num, info in self.grid_info.items():
            x1, x2 = info['x_range']
            y1, y2 = info['y_range']
            # 切割图片
            grid_img = img[y1:y2, x1:x2]
            grid_images[grid_num] = grid_img
        return grid_images

    def get_text_size(self, draw, text, font):
        """

        :param draw(ImageDraw.Draw):
        :param text:
        :param font:
        :return: (宽，高)
        """
        bbox = draw.textbbox((0,0), text, font)  # left top right bottom
        return (bbox[2] - bbox[0], bbox[3] - bbox[1])

    def generate_target_image(self, target):
        """生成目标文字图片 100x100，底色rgba(255,247,230,1)，文字颜色#ff7a00"""
        # 创建PIL图片
        img = Image.new('RGBA', (100, 100), (255, 247, 230, 255))
        draw = ImageDraw.Draw(img)
        # 设置字体
        # 尝试多种字体大小
        font_size = [50, 55, 60, 65]
        best_font = None
        best_size = None
        for size in font_size:
            try:
                font = ImageFont.truetype(self.font_path, size)
                text_width, text_height = self.get_text_size(draw, target, font=font)
                if text_width <= 80 and text_height <= 80:  # 确保文字在图片内
                    best_font = font
                    best_size = (text_width, text_height)
            except:
                continue
        if not best_font:
            best_font = ImageFont.load_default()
            best_size = self.get_text_size(draw, target, font=best_font)
        # 计算文字位置（居中）
        text_width, text_height = best_size
        x = (100 - text_width) // 2
        y = (100 - text_height) // 2
        # 绘制文字
        draw.text((x, y), str(target), font=best_font, fill=(255, 122, 0, 255))  # #ff7a00的RGBA值
        # 转换为OpenCV格式（BGR）
        img_cv = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
        return img_cv

    def find_best_match(self, big_image, target_image):
        """
        :param big_image: 大图
        :param target_image: 目标图片
        :return: 找到的坐标
        """
        # # 1. 读取原图和模板
        # img = cv2.imread(big_image)  # 大图
        # tpl = cv2.imread(target_image)  # 要找的小图

        # 获取模板宽高
        h, w = target_image.shape[:2]

        # 2. 执行模板匹配
        # 常用方法：cv2.TM_CCOEFF_NORMED（效果最稳）
        res = cv2.matchTemplate(big_image, target_image, cv2.TM_CCOEFF_NORMED)
        # print(res)
        res.max()

        # 3. 设置阈值，找到所有匹配位置
        threshold = int(float(res.max()) * 10) / 10
        loc = np.where(res >= threshold)
        matches = []
        # 4. 遍历并画出矩形框
        for pt in zip(*loc[::-1]):
            x1, y1 = pt
            x2 = x1 + w
            y2 = y1 + h
            matches.append((x1, y1, x2, y2))
            cv2.rectangle(big_image, (x1, y1), (x2, y2), (0, 0, 255), 2)
            break
        print(matches)
        coordinates_t = matches[0]
        coordinates = (coordinates_t[0], coordinates_t[1])
        spx = random.randint(10, 20)
        spy = random.randint(10, 20)
        coordinates_center = {'x': int(coordinates[0] + spx), 'y': int(coordinates[1] + spy)}
        print(coordinates_center)

        # for pt in zip(*loc[::-1]):
        #     # print(pt)
        #     cv2.rectangle(img, pt, (pt[0] + w, pt[1] + h), (0, 0, 255), 2)

        # 5. 显示结果
        # cv2.imshow("result", big_image)
        # cv2.waitKey(0)
        # cv2.destroyAllWindows()

        return coordinates_center

    def match_targets(self):
        """
        预处理图片->切割->生成目标图片->匹配
        :return:匹配结果与每个目标的最佳匹配位置和相似度
        """
        processed_img, captcha_id, target_texts = self.preprocess_image()
        center_coordinates = []
        for text in target_texts:
            # 生成目标图片
            target_img = self.generate_target_image(text)
            # 找到最佳匹配
            center_coordinates.append(self.find_best_match(processed_img, target_img))
        return center_coordinates, captcha_id, self.s



def get_question_8_result():
    """图文点选"""
    url = "https://match.yuanrenxue.cn/api/question/8"
    headers = {
        "accept": "application/json, text/javascript, */*; q=0.01",
        # "accept-encoding": "gzip, deflate, br, zstd",
        "accept-language": "zh-CN,zh;q=0.9",
        "cookie": "Hm_lvt_f80b2b389f44bbfb3bfe1704817d44e0=1788672761; HMACCOUNT=A35B15993DAC6AD7; sessionid=ppfzazeku5s0whod6a2dmxcguq6ot0e0; Hm_lvt_434c501fe98c1a8ec74b813751d4e3e3=1788752447; HMACCOUNT=3DAF346FD41F2174; Hm_lpvt_434c501fe98c1a8ec74b813751d4e3e3=1788752500; Hm_lpvt_f80b2b389f44bbfb3bfe1704817d44e0=1788755465",
        "priority": "u=1, i",
        "referer": "https://match.yuanrenxue.cn/match/8",
        "sec-ch-ua": "\"Chromium\";v=\"146\", \"Not-A.Brand\";v=\"24\", \"Google Chrome\";v=\"146\"",
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": "\"Windows\"",
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-origin",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36",
        "x-requested-with": "XMLHttpRequest"
    }
    # 获取点选坐标
    # 初始化匹配器
    matcher = ImageMatcher()
    retry_times = 0
    page = 0
    sum_data = 0
    while True:
        try:
            if page >= 5:
                break
            center_coordinates, captcha_id, s = matcher.match_targets()
            # 输出结果
            print(f'中心坐标：{center_coordinates}')
            # 请求接口验证坐标
            checK_res = matcher.check_img(captcha_id, center_coordinates)
            print(checK_res)
            if not checK_res['ok']:
                retry_times += 1
                print(f'检验图片第{retry_times}次！')
                time.sleep(5)
                continue
            page += 1
            s.headers.clear()
            s.headers.update(headers)
            time.sleep(5)
            if page == 5:
                headers['user-agent'] = 'yuanrenxue'
                s.headers.update(headers)
            params = {
                "page": page,
                "pageSize": "10",
                "kw": "",
            }
            try:
                r = s.get(url=url, params=params, verify=False)
                if r.status_code == 200:
                    data = r.json()['data']
                    sum_data += sum(data)
                    print(f'{page}----{data}')
                    print(f"翻第{str(page)}页，累计求和:{sum_data}")
                else:
                    print(f'error:{r.status_code}-----{r.text}')
            except Exception as e:
                raise ValueError(e)

        except Exception as e:
            print(f'发生错误:{e}')


if __name__ == '__main__':
    get_question_8_result()