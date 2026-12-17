import platform,sys,cv2,numpy,shapely
print(platform.platform(),platform.freedesktop_os_release()['PRETTY_NAME'] if sys.platform=='linux' else '')
print(sys.version)
print('OpenCV',cv2.__version__,'NumPy',numpy.__version__,'Shapely',shapely.__version__,'GEOS',shapely.geos_version_string)
