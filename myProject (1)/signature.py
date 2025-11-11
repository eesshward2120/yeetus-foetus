import cv2
from skimage.metrics import structural_similarity as ssim

def match(path1, path2):
    # Read the images
    img1 = cv2.imread(path1)
    img2 = cv2.imread(path2)

    # Convert to grayscale
    gray1 = cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY)
    gray2 = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)

    # Resize images to ensure consistency in comparison
    gray1 = cv2.resize(gray1, (300, 300))
    gray2 = cv2.resize(gray2, (300, 300))

    # Display both images before proceeding with similarity calculation
    cv2.imshow("Signature 1", gray1)
    cv2.imshow("Signature 2", gray2)
    
    # Wait for user to press any key to close the windows
    cv2.waitKey(0)
    cv2.destroyAllWindows()

    # Threshold images for contour detection
    _, thresh1 = cv2.threshold(gray1, 128, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    _, thresh2 = cv2.threshold(gray2, 128, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

    # Find contours
    contours1, _ = cv2.findContours(thresh1, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    contours2, _ = cv2.findContours(thresh2, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # Calculate contour difference
    contour_diff = abs(len(contours1) - len(contours2))

    # Contour matching score
    contour_match_score = cv2.matchShapes(thresh1, thresh2, cv2.CONTOURS_MATCH_I1, 0.0)
    contour_match_score = 100 - (contour_match_score * 100)

    # Calculate SSIM
    ssim_value = ssim(gray1, gray2) * 100

    # Return the values as a tuple
    return ssim_value, contour_diff, contour_match_score