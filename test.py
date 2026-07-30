import cv2

image = cv2.imread('Widea/Widea/fnaf2.png')
cv2.namedWindow("FullScreen Image", cv2.WND_PROP_FULLSCREEN)
cv2.setWindowProperty("FullScreen Image", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

# Show the image
cv2.imshow("FullScreen Image", image)
cv2.waitKey(100)
cv2.destroyAllWindows()