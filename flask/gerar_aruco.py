import cv2
import cv2.aruco as aruco

aruco_dict = aruco.getPredefinedDictionary(aruco.DICT_4X4_50)

for i in range(1, 6):
    marker = aruco.generateImageMarker(aruco_dict, i, 300)
    cv2.imwrite(f"aruco_{i}.png", marker)
