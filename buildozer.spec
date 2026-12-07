
[app]

android.api = 35
android.ndk = 28c
android.sdk_path = /usr/local/lib/android/sdk
android.ndk_path = /usr/local/lib/android/sdk/ndk/28.2.13676358
android.accept_sdk_license = True
android.skip_update = True


title = Siddharth Maths Calculator 

package.name = mathsmaster

package.domain = org.school

source.dir = .

source.include_exts = py,png,jpg,kv,atlas

version = 1.0.0

requirements = python3,kivy

p4a.branch = develop

orientation = portrait

fullscreen = 0

android.permissions =

android.minapi = 24

android.archs = arm64-v8a

[buildozer]

log_level = 2

warn_on_root = 1
