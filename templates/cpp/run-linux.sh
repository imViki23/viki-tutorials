cmake --preset android
cmake --build --preset android
adb push out/build/android/template-cpp /data/local/tmp/template-cpp
adb shell chmod 755 /data/local/tmp/template-cpp
# adb shell "LD_LIBRARY_PATH=/vendor/lib64:/data/local/tmp /data/local/tmp/template-cpp --version"
adb shell "/data/local/tmp/template-cpp"
