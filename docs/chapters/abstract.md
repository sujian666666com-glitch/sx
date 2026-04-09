## 摘要

随着教育信息化建设的持续推进，考试阅卷环节的自动化与高效化已成为教学管理中的重要需求。传统的手工阅卷方式不仅耗时费力，而且在面对大规模考试时容易出现人为差错。光学标记识别（Optical Mark Recognition, OMR）技术为答题卡的自动化批阅提供了一种切实可行的技术路径。本文针对教学场景中客观题考试的阅卷需求，设计并实现了一套基于前后端分离架构的答题卡识别系统。

本系统后端采用 Python 3 结合 FastAPI 框架构建 RESTful API 服务，利用 OpenCV 与 NumPy 完成图像处理与识别计算；前端基于 Vue 3 与 Vite 搭建交互界面，通过 axios 发起 HTTP 请求，并借助 Vite 的开发代理机制实现前后端联调。

在核心识别算法方面，本文设计了一套完整的图像处理流水线：首先对输入图像进行灰度化与高斯滤波降噪处理；其次运用 Canny 边缘检测算子提取图像边缘，通过轮廓查找定位答题卡的四边形外轮廓；随后执行透视变换，将倾斜或变形的答题卡区域校正为 700×900 像素的标准尺寸；再采用 Otsu 自适应阈值算法进行二值化分割；最终依据预定义的模板坐标截取各选项气泡的感兴趣区域（ROI），以黑色像素占比是否超过 0.25 作为阈值判定填涂状态。

在功能层面，系统支持单张答题卡识别与批量扫描两种模式，提供标准答案的在线录入与修改功能，能够自动完成评分并按总分进行排名。经实际测试，系统对两个班级各 40 名学生的答题卡进行了批量扫描与识别，运行稳定，识别结果准确，验证了该方案在教学阅卷场景中的可行性与实用性。

**关键词：** 答题卡识别；光学标记识别（OMR）；OpenCV；透视变换；FastAPI；Vue.js

## Abstract

With the continuous advancement of educational informatization, the automation and efficiency of exam grading have become critical requirements in teaching management. Traditional manual grading is not only time-consuming and labor-intensive but also prone to human errors when handling large-scale examinations. Optical Mark Recognition (OMR) technology offers a practical approach to the automated scoring of answer sheets. To address the grading demands of objective-question examinations in educational settings, this paper designs and implements an answer sheet recognition system based on a separated front-end and back-end architecture.

The back end of the system is built with Python 3 and the FastAPI framework to provide RESTful API services, leveraging OpenCV and NumPy for image processing and recognition computation. The front end is developed using Vue 3 and Vite, with axios handling HTTP requests and the Vite development proxy facilitating front-end and back-end integration.

For the core recognition algorithm, this paper designs a complete image processing pipeline. The input image is first converted to grayscale and denoised using a Gaussian filter. The Canny edge detector is then applied to extract edges, and contour detection is used to locate the quadrilateral outline of the answer sheet. A perspective transform is subsequently performed to rectify tilted or deformed answer sheet regions into a standardized size of 700 by 900 pixels. Otsu's adaptive thresholding algorithm is employed for binarization, after which the regions of interest (ROIs) corresponding to individual bubbles are extracted based on predefined template coordinates. A fill status is determined by whether the ratio of black pixels within each ROI exceeds a threshold of 0.25.

In terms of functionality, the system supports both single-sheet recognition and batch scanning modes. It provides online entry and modification of standard answers, enables automatic scoring, and ranks results by total score. In practical testing, the system performed batch scanning and recognition of answer sheets from two classes of 40 students each, operating stably with accurate recognition results, thereby validating the feasibility and practicality of the proposed approach in real-world exam grading scenarios.

**Keywords:** Answer Sheet Recognition; OMR; OpenCV; Perspective Transform; FastAPI; Vue.js
