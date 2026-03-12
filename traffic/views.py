# # import base64
# # import numpy as np
# # import cv2
# # from django.http import JsonResponse
# # import json
# # from . import utils  # Your utility functions for signal logic
# # from django.views.decorators.csrf import ensure_csrf_cookie
# # from django.shortcuts import render

# # # REST Framework for API-style view
# # from rest_framework.views import APIView
# # from rest_framework.response import Response
# # from rest_framework.permissions import AllowAny

# # # Roboflow accident-detection model
# # from roboflow import Roboflow

# # from django.contrib.auth.models import User, Group
# # from django.contrib.auth.decorators import user_passes_test, login_required
# # from django.shortcuts import render, redirect
# # from django.contrib import messages

# # def is_admin(user):
# #     return user.is_authenticated and user.groups.filter(name="Admin").exists()

# # @login_required
# # @user_passes_test(is_admin)
# # def manage_controllers(request):
# #     controller_group = Group.objects.get(name="Controller")
# #     controllers = User.objects.filter(groups=controller_group)

# #     if request.method == "POST":
# #         action = request.POST.get("action")

# #         if action == "add":
# #             username = request.POST.get("username")
# #             password = request.POST.get("password")
# #             # Basic validation (expand as needed)
# #             if not username or not password:
# #                 messages.error(request, "Username and password required.")
# #             elif User.objects.filter(username=username).exists():
# #                 messages.error(request, "Username already exists.")
# #             else:
# #                 new_user = User.objects.create_user(username=username, password=password)
# #                 controller_group.user_set.add(new_user)
# #                 messages.success(request, f"Controller user '{username}' created.")

# #         elif action == "delete":
# #             user_id = request.POST.get("user_id")
# #             try:
# #                 user_to_delete = User.objects.get(id=user_id)
# #                 if user_to_delete.groups.filter(name="Controller").exists():
# #                     user_to_delete.delete()
# #                     messages.success(request, f"Controller user '{user_to_delete.username}' deleted.")
# #                 else:
# #                     messages.error(request, "Selected user is not a Controller.")
# #             except User.DoesNotExist:
# #                 messages.error(request, "User not found.")

# #         # Redirect to clear POST data
# #         return redirect("manage_controllers")

# #     return render(request, "manage_controllers.html", {"controllers": controllers})

# # # ========== Roboflow Accident Model Setup ==========
# # # In production, read API key from environment instead of hardcoding.
# # ROBOFLOW_API_KEY = "9Ha923CdSsjGvTbl85wH"
# # ROBOFLOW_PROJECT = "accident-detection-model"  # project slug
# # ROBOFLOW_VERSION = 2

# # rf = Roboflow(api_key=ROBOFLOW_API_KEY)
# # rf_project = rf.workspace().project(ROBOFLOW_PROJECT)
# # rf_model = rf_project.version(ROBOFLOW_VERSION).model
# # # ===================================================


# # def base64_to_img(base64_str):
# #     """
# #     Convert base64 image string from the browser to a NumPy image array (OpenCV BGR).
# #     Input is like: 'data:image/jpeg;base64,...'
# #     """
# #     header, data = base64_str.split(",", 1)
# #     img_bytes = base64.b64decode(data)
# #     img_array = np.frombuffer(img_bytes, np.uint8)
# #     img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
# #     return img


# # def receive_frame(request):
# #     """
# #     Main endpoint for traffic lane camera frames.
# #     - Accepts POST JSON with {image: base64_frame, lane: "North"/"East"/...}
# #     - Uses YOLOv8 lane logic from utils.process_frame_for_lane
# #     - Returns lane-wise vehicle counts, green time, etc.
# #     """
# #     if request.method == "POST":
# #         try:
# #             data = json.loads(request.body.decode("utf-8"))

# #             img_data = data.get("image", "")
# #             lane_name = data.get("lane", "")

# #             if not img_data or "," not in img_data or not lane_name:
# #                 return JsonResponse(
# #                     {"error": "Invalid or missing image/lane data"},
# #                     status=400,
# #                 )

# #             img_bytes = base64.b64decode(img_data.split(",")[1])
# #             np_arr = np.frombuffer(img_bytes, np.uint8)
# #             frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
# #             if frame is None:
# #                 return JsonResponse({"error": "Could not decode image"}, status=400)

# #             # Your existing lane logic (YOLOv8 vehicle counting + green time)
# #             result = utils.process_frame_for_lane(frame, lane_name)
# #             return JsonResponse(result)

# #         except Exception as e:
# #             return JsonResponse({"error": str(e)}, status=500)

# #     return JsonResponse({"error": "Invalid request"}, status=400)


# # class AccidentDetectView(APIView):
# #     """
# #     API endpoint for center intersection video.
# #     - Frontend sends: { "image": "<base64 frame>" }
# #     - Backend:
# #         * Decodes frame
# #         * Sends to Roboflow accident model
# #         * Returns { "accident": true/false }
# #     """

# #     permission_classes = [AllowAny]

# #     def post(self, request):
# #         try:
# #             base64_img = request.data.get("image", "")
# #             if not base64_img or "," not in base64_img:
# #                 return Response({"error": "Invalid image"}, status=400)

# #             frame = base64_to_img(base64_img)
# #             if frame is None:
# #                 return Response({"error": "Decode failed"}, status=400)

# #             # Call Roboflow API directly with the frame (in-memory)
# #             result = rf_model.predict(
# #                 frame,
# #                 confidence=30,  # %; threshold inside Roboflow
# #                 overlap=30
# #             ).json()

# #             # Consider accident present if at least one prediction
# #             predictions = result.get("predictions", [])
# #             accident_found = len(predictions) > 0

# #             return Response({"accident": accident_found})

# #         except Exception as e:
# #             return Response({"error": str(e)}, status=500)


# # @ensure_csrf_cookie
# # def traffic_dashboard(request):
# #     """Render the main live dashboard page (template: live.html)."""
# #     return render(request, "live.html")


# # def about(request):
# #     """Render the about page (template: about.html)."""
# #     return render(request, "about.html")


# # def home(request):
# #     """Render the dashboard landing page (template: dashboard.html)."""
# #     return render(request, "dashboard.html")


# # import base64
# # import numpy as np
# # import cv2
# # import json

# # from django.http import JsonResponse
# # from django.shortcuts import render, redirect, get_object_or_404
# # from django.views.decorators.csrf import ensure_csrf_cookie
# # from django.contrib import messages
# # from django.contrib.auth import logout as auth_logout
# # from django.contrib.auth.models import User, Group
# # from django.contrib.auth.decorators import user_passes_test, login_required

# # from rest_framework.views import APIView
# # from rest_framework.response import Response
# # from rest_framework.permissions import AllowAny

# # from roboflow import Roboflow

# # from . import utils
# # # from .models import AccidentEvent, Intersection  # you will create these later


# # # ---------- Helpers ----------

# # def base64_to_img(base64_str):
# #     """
# #     Convert base64 image string from the browser to a NumPy image array (OpenCV BGR).
# #     Input is like: 'data:image/jpeg;base64,...'
# #     """
# #     header, data = base64_str.split(",", 1)
# #     img_bytes = base64.b64decode(data)
# #     img_array = np.frombuffer(img_bytes, np.uint8)
# #     img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
# #     return img


# # def is_admin(user):
# #     return user.is_authenticated and user.groups.filter(name="Admin").exists()


# # def is_controller(user):
# #     return user.is_authenticated and user.groups.filter(name="Controller").exists()


# # # ---------- Roboflow Accident Model Setup ----------

# # ROBOFLOW_API_KEY = "9Ha923CdSsjGvTbl85wH"   # move to env in production
# # ROBOFLOW_PROJECT = "accident-detection-model"
# # ROBOFLOW_VERSION = 2

# # rf = Roboflow(api_key=ROBOFLOW_API_KEY)
# # rf_project = rf.workspace().project(ROBOFLOW_PROJECT)
# # rf_model = rf_project.version(ROBOFLOW_VERSION).model


# # # ---------- Views ----------

# # @login_required
# # @user_passes_test(is_admin)
# # def manage_controllers(request):
# #     controller_group, _ = Group.objects.get_or_create(name="Controller")
# #     controllers = User.objects.filter(groups=controller_group)

# #     if request.method == "POST":
# #         action = request.POST.get("action")

# #         if action == "add":
# #             username = request.POST.get("username")
# #             password = request.POST.get("password")
# #             if not username or not password:
# #                 messages.error(request, "Username and password required.")
# #             elif User.objects.filter(username=username).exists():
# #                 messages.error(request, "Username already exists.")
# #             else:
# #                 new_user = User.objects.create_user(username=username, password=password)
# #                 controller_group.user_set.add(new_user)
# #                 messages.success(request, f"Controller user '{username}' created.")

# #         elif action == "delete":
# #             user_id = request.POST.get("user_id")
# #             try:
# #                 user_to_delete = User.objects.get(id=user_id)
# #                 if user_to_delete.groups.filter(name="Controller").exists():
# #                     username = user_to_delete.username
# #                     user_to_delete.delete()
# #                     messages.success(request, f"Controller user '{username}' deleted.")
# #                 else:
# #                     messages.error(request, "Selected user is not a Controller.")
# #             except User.DoesNotExist:
# #                 messages.error(request, "User not found.")

# #         return redirect("manage_controllers")

# #     return render(request, "manage_controllers.html", {"controllers": controllers})


# # def receive_frame(request):
# #     """
# #     Lane traffic logic:
# #     - POST JSON: {image: base64_frame, lane: "North"/...}
# #     - Uses utils.process_frame_for_lane
# #     """
# #     if request.method == "POST":
# #         try:
# #             data = json.loads(request.body.decode("utf-8"))
# #             img_data = data.get("image", "")
# #             lane_name = data.get("lane", "")

# #             if not img_data or "," not in img_data or not lane_name:
# #                 return JsonResponse({"error": "Invalid or missing image/lane data"}, status=400)

# #             img_bytes = base64.b64decode(img_data.split(",")[1])
# #             np_arr = np.frombuffer(img_bytes, np.uint8)
# #             frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
# #             if frame is None:
# #                 return JsonResponse({"error": "Could not decode image"}, status=400)

# #             result = utils.process_frame_for_lane(frame, lane_name)
# #             return JsonResponse(result)

# #         except Exception as e:
# #             return JsonResponse({"error": str(e)}, status=500)

# #     return JsonResponse({"error": "Invalid request"}, status=400)


# # class AccidentDetectView(APIView):
# #     """
# #     Center camera accident detection:
# #     - POST JSON: { "image": "<base64 frame>" }
# #     - Returns { "accident": true/false }
# #     """

# #     permission_classes = [AllowAny]

# #     def post(self, request):
# #         try:
# #             base64_img = request.data.get("image", "")
# #             if not base64_img or "," not in base64_img:
# #                 return Response({"error": "Invalid image"}, status=400)

# #             frame = base64_to_img(base64_img)
# #             if frame is None:
# #                 return Response({"error": "Decode failed"}, status=400)

# #             result = rf_model.predict(frame, confidence=30, overlap=30).json()
# #             predictions = result.get("predictions", [])
# #             accident_found = len(predictions) > 0

#             # OPTIONAL: save basic event (later when AccidentEvent model exists)
#             # if accident_found:
#             #     intersection = Intersection.objects.first()
#             #     AccidentEvent.objects.create(
#             #         intersection=intersection,
#             #         confidence=predictions[0]["confidence"],
#             #     )

# #             return Response({"accident": accident_found})
# #         except Exception as e:
# #             return Response({"error": str(e)}, status=500)


# # @ensure_csrf_cookie
# # def traffic_dashboard(request):
# #     return render(request, "live.html")


# # def about(request):
# #     return render(request, "about.html")


# # def home(request):
# #     return render(request, "dashboard.html")


# # @login_required
# # @user_passes_test(is_admin)
# # def admin_dashboard(request):
# #     intersections = Intersection.objects.all() if hasattr(Intersection, "objects") else []
# #     controllers_count = User.objects.filter(groups__name="Controller").count()
# #     pending_accidents = AccidentEvent.objects.filter(verified__isnull=True).count() if hasattr(AccidentEvent, "objects") else 0
# #     context = {
# #         "intersections": intersections,
# #         "controllers_count": controllers_count,
# #         "pending_accidents": pending_accidents,
# #     }
# #     return render(request, "admin_dashboard.html", context)

# # @login_required
# # @user_passes_test(is_admin)
# # def admin_dashboard(request):
# #     # Temporary placeholders until models are defined
# #     intersections = []
# #     controllers_count = User.objects.filter(groups__name="Controller").count()
# #     pending_accidents = 0
# #     context = {
# #         "intersections": intersections,
# #         "controllers_count": controllers_count,
# #         "pending_accidents": pending_accidents,
# #     }
# #     return render(request, "admin_dashboard.html", context)

# # @login_required
# # @user_passes_test(is_controller)
# # def controller_dashboard(request):
# #     accident_events = []  # no DB yet
# #     return render(request, "controller_dashboard.html", {"accident_events": accident_events})









# # import base64
# # import json

# # import cv2
# # import numpy as np
# # from roboflow import Roboflow
# # from rest_framework.views import APIView
# # from rest_framework.response import Response
# # from rest_framework.permissions import AllowAny

# # from django.http import JsonResponse
# # from django.shortcuts import render, redirect
# # from django.views.decorators.csrf import ensure_csrf_cookie
# # from django.contrib import messages
# # from django.contrib.auth import logout as auth_logout
# # from django.contrib.auth.models import User, Group
# # from django.contrib.auth.decorators import user_passes_test, login_required

# # from . import utils


# # # ---------- Helpers ----------

# # def base64_to_img(base64_str):
# #     """
# #     Convert base64 image string from the browser to a NumPy image array (OpenCV BGR).
# #     Input is like: 'data:image/jpeg;base64,...'
# #     """
# #     header, data = base64_str.split(",", 1)
# #     img_bytes = base64.b64decode(data)
# #     img_array = np.frombuffer(img_bytes, np.uint8)
# #     img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
# #     return img


# # def is_admin(user):
# #     return user.is_authenticated and user.groups.filter(name="Admin").exists()


# # def is_controller(user):
# #     return user.is_authenticated and user.groups.filter(name="Controller").exists()


# # # ---------- Custom logout (accepts GET) ----------

# # @login_required
# # def logout_view(request):
# #     auth_logout(request)
# #     return redirect("login")


# # # ---------- Roboflow Accident Model Setup ----------

# # ROBOFLOW_API_KEY = "9Ha923CdSsjGvTbl85wH"   # move to env in production
# # ROBOFLOW_PROJECT = "accident-detection-model"
# # ROBOFLOW_VERSION = 2

# # rf = Roboflow(api_key=ROBOFLOW_API_KEY)
# # rf_project = rf.workspace().project(ROBOFLOW_PROJECT)
# # rf_model = rf_project.version(ROBOFLOW_VERSION).model


# # # ---------- Admin: manage controllers ----------

# # @login_required
# # @user_passes_test(is_admin)
# # def manage_controllers(request):
# #     controller_group, _ = Group.objects.get_or_create(name="Controller")
# #     controllers = User.objects.filter(groups=controller_group)

# #     if request.method == "POST":
# #         action = request.POST.get("action")

# #         if action == "add":
# #             username = request.POST.get("username")
# #             password = request.POST.get("password")
# #             if not username or not password:
# #                 messages.error(request, "Username and password required.")
# #             elif User.objects.filter(username=username).exists():
# #                 messages.error(request, "Username already exists.")
# #             else:
# #                 new_user = User.objects.create_user(username=username, password=password)
# #                 controller_group.user_set.add(new_user)
# #                 messages.success(request, f"Controller user '{username}' created.")

# #         elif action == "delete":
# #             user_id = request.POST.get("user_id")
# #             try:
# #                 user_to_delete = User.objects.get(id=user_id)
# #                 if user_to_delete.groups.filter(name="Controller").exists():
# #                     username = user_to_delete.username
# #                     user_to_delete.delete()
# #                     messages.success(request, f"Controller user '{username}' deleted.")
# #                 else:
# #                     messages.error(request, "Selected user is not a Controller.")
# #             except User.DoesNotExist:
# #                 messages.error(request, "User not found.")

# #         return redirect("manage_controllers")

# #     return render(request, "manage_controllers.html", {"controllers": controllers})


# # # ---------- Traffic lane API ----------

# # def receive_frame(request):
# #     """
# #     Lane traffic logic:
# #     - POST JSON: {image: base64_frame, lane: "North"/...}
# #     - Uses utils.process_frame_for_lane
# #     """
# #     if request.method == "POST":
# #         try:
# #             data = json.loads(request.body.decode("utf-8"))
# #             img_data = data.get("image", "")
# #             lane_name = data.get("lane", "")

# #             if not img_data or "," not in img_data or not lane_name:
# #                 return JsonResponse({"error": "Invalid or missing image/lane data"}, status=400)

# #             img_bytes = base64.b64decode(img_data.split(",")[1])
# #             np_arr = np.frombuffer(img_bytes, np.uint8)
# #             frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
# #             if frame is None:
# #                 return JsonResponse({"error": "Could not decode image"}, status=400)

# #             result = utils.process_frame_for_lane(frame, lane_name)
# #             return JsonResponse(result)

# #         except Exception as e:
# #             return JsonResponse({"error": str(e)}, status=500)

# #     return JsonResponse({"error": "Invalid request"}, status=400)


# # # ---------- Accident detection API ----------

# # class AccidentDetectView(APIView):
# #     """
# #     Center camera accident detection:
# #     - POST JSON: { "image": "<base64 frame>" }
# #     - Returns { "accident": true/false }
# #     """

# #     permission_classes = [AllowAny]

# #     def post(self, request):
# #         try:
# #             base64_img = request.data.get("image", "")
# #             if not base64_img or "," not in base64_img:
# #                 return Response({"error": "Invalid image"}, status=400)

# #             frame = base64_to_img(base64_img)
# #             if frame is None:
# #                 return Response({"error": "Decode failed"}, status=400)

# #             result = rf_model.predict(frame, confidence=30, overlap=30).json()
# #             predictions = result.get("predictions", [])
# #             accident_found = len(predictions) > 0

# #             # Later you can save events to DB here
# #             return Response({"accident": accident_found})
# #         except Exception as e:
# #             return Response({"error": str(e)}, status=500)


# # # ---------- Simple pages ----------

# # @ensure_csrf_cookie
# # def traffic_dashboard(request):
# #     return render(request, "live.html")


# # def about(request):
# #     return render(request, "about.html")


# # def home(request):
# #     return render(request, "dashboard.html")


# # # ---------- Dashboards (placeholders, no DB yet) ----------

# # @login_required
# # @user_passes_test(is_admin)
# # def admin_dashboard(request):
# #     intersections = []  # placeholder
# #     controllers_count = User.objects.filter(groups__name="Controller").count()
# #     pending_accidents = 0
# #     context = {
# #         "intersections": intersections,
# #         "controllers_count": controllers_count,
# #         "pending_accidents": pending_accidents,
# #     }
# #     return render(request, "admin_dashboard.html", context)


# # @login_required
# # @user_passes_test(is_controller)
# # def controller_dashboard(request):
# #     accident_events = []  # placeholder
# #     return render(request, "controller_dashboard.html", {"accident_events": accident_events})










# # import base64
# # import json

# # import cv2
# # import numpy as np
# # from roboflow import Roboflow
# # from rest_framework.views import APIView
# # from rest_framework.response import Response
# # from rest_framework.permissions import AllowAny

# # from django.http import JsonResponse
# # from django.shortcuts import render, redirect
# # from django.views.decorators.csrf import ensure_csrf_cookie
# # from django.contrib import messages
# # from django.contrib.auth import logout as auth_logout
# # from django.contrib.auth.models import User, Group
# # from django.contrib.auth.decorators import user_passes_test, login_required
# # from .models import Intersection, AccidentEvent 
# # from django.contrib.auth.models import User, Group

# # from . import utils


# # # ---------- Helpers ----------

# # def base64_to_img(base64_str):
# #     """
# #     Convert base64 image string from the browser to a NumPy image array (OpenCV BGR).
# #     Input is like: 'data:image/jpeg;base64,...'
# #     """
# #     header, data = base64_str.split(",", 1)
# #     img_bytes = base64.b64decode(data)
# #     img_array = np.frombuffer(img_bytes, np.uint8)
# #     img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
# #     return img


# # def is_admin(user):
# #     return user.is_authenticated and user.groups.filter(name="Admin").exists() or user.is_superuser


# # def is_controller(user):
# #     return user.is_authenticated and user.groups.filter(name="Controller").exists()


# # # ---------- Custom logout (accepts GET) ----------

# # @login_required
# # def logout_view(request):
# #     auth_logout(request)
# #     return redirect("login")


# # # ---------- Roboflow Accident Model Setup ----------

# # ROBOFLOW_API_KEY = "9Ha923CdSsjGvTbl85wH"   # move to env in production
# # ROBOFLOW_PROJECT = "accident-detection-model"
# # ROBOFLOW_VERSION = 2

# # rf = Roboflow(api_key=ROBOFLOW_API_KEY)
# # rf_project = rf.workspace().project(ROBOFLOW_PROJECT)
# # rf_model = rf_project.version(ROBOFLOW_VERSION).model


# # # ---------- Admin: manage controllers ----------

# # @login_required
# # @user_passes_test(is_admin)
# # def manage_controllers(request):
# #     controller_group, _ = Group.objects.get_or_create(name="Controller")
# #     controllers = User.objects.filter(groups=controller_group)

# #     if request.method == "POST":
# #         action = request.POST.get("action")

# #         if action == "add":
# #             username = request.POST.get("username")
# #             password = request.POST.get("password")
# #             if not username or not password:
# #                 messages.error(request, "Username and password required.")
# #             elif User.objects.filter(username=username).exists():
# #                 messages.error(request, "Username already exists.")
# #             else:
# #                 new_user = User.objects.create_user(username=username, password=password)
# #                 controller_group.user_set.add(new_user)
# #                 messages.success(request, f"Controller user '{username}' created.")

# #         elif action == "delete":
# #             user_id = request.POST.get("user_id")
# #             try:
# #                 user_to_delete = User.objects.get(id=user_id)
# #                 if user_to_delete.groups.filter(name="Controller").exists():
# #                     username = user_to_delete.username
# #                     user_to_delete.delete()
# #                     messages.success(request, f"Controller user '{username}' deleted.")
# #                 else:
# #                     messages.error(request, "Selected user is not a Controller.")
# #             except User.DoesNotExist:
# #                 messages.error(request, "User not found.")

# #         return redirect("manage_controllers")

# #     return render(request, "manage_controllers.html", {"controllers": controllers})


# # # ---------- Traffic lane API ----------

# # def receive_frame(request):
# #     """
# #     Lane traffic logic:
# #     - POST JSON: {image: base64_frame, lane: "North"/...}
# #     - Uses utils.process_frame_for_lane
# #     """
# #     if request.method == "POST":
# #         try:
# #             data = json.loads(request.body.decode("utf-8"))
# #             img_data = data.get("image", "")
# #             lane_name = data.get("lane", "")

# #             if not img_data or "," not in img_data or not lane_name:
# #                 return JsonResponse({"error": "Invalid or missing image/lane data"}, status=400)

# #             img_bytes = base64.b64decode(img_data.split(",")[1])
# #             np_arr = np.frombuffer(img_bytes, np.uint8)
# #             frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
# #             if frame is None:
# #                 return JsonResponse({"error": "Could not decode image"}, status=400)

# #             result = utils.process_frame_for_lane(frame, lane_name)
# #             return JsonResponse(result)

# #         except Exception as e:
# #             return JsonResponse({"error": str(e)}, status=500)

# #     return JsonResponse({"error": "Invalid request"}, status=400)


# # # ---------- Accident detection API ----------

# # class AccidentDetectView(APIView):
# #     """
# #     Center camera accident detection:
# #     - POST JSON: { "image": "<base64 frame>" }
# #     - Returns { "accident": true/false }
# #     """

# #     permission_classes = [AllowAny]

# #     def post(self, request):
# #         try:
# #             base64_img = request.data.get("image", "")
# #             if not base64_img or "," not in base64_img:
# #                 return Response({"error": "Invalid image"}, status=400)

# #             frame = base64_to_img(base64_img)
# #             if frame is None:
# #                 return Response({"error": "Decode failed"}, status=400)

# #             result = rf_model.predict(frame, confidence=30, overlap=30).json()
# #             predictions = result.get("predictions", [])
# #             accident_found = len(predictions) > 0

# #             return Response({"accident": accident_found})
# #         except Exception as e:
# #             return Response({"error": str(e)}, status=500)


# # # ---------- Live Control (Admin-Only) ----------

# # @login_required
# # @user_passes_test(is_admin)
# # @ensure_csrf_cookie
# # def traffic_dashboard(request):
# #     return render(request, "live.html")


# # # ---------- Simple pages ----------

# # def about(request):
# #     return render(request, "about.html")


# # def home(request):
# #     return render(request, "dashboard.html")


# # # ---------- Dashboards ----------

# # @login_required
# # @user_passes_test(is_admin)
# # def admin_dashboard(request):
# #     intersections = Intersection.objects.all()  
# #     controllers_count = User.objects.filter(groups__name="Controller").count()
# #     pending_accidents = AccidentEvent.objects.filter(status='pending').count()
# #     context = {
# #         "intersections": intersections,
# #         "controllers_count": controllers_count,
# #         "pending_accidents": pending_accidents,
# #     }
# #     return render(request, "admin_dashboard.html", context)


# # @login_required
# # @user_passes_test(is_controller)
# # def controller_dashboard(request):
# #     accident_events = []  
# #     return render(request, "controller_dashboard.html", {"accident_events": accident_events})


# # # @login_required
# # # @user_passes_test(is_controller)
# # # def controller_dashboard(request):
# # #     pending_accidents = AccidentEvent.objects.filter(verified__isnull=True).order_by("-timestamp") if hasattr(AccidentEvent, "objects") else []
# # #     return render(request, "controller_dashboard.html", {"accident_events": pending_accidents})


# # # @login_required
# # # @user_passes_test(is_controller)
# # # def verify_accident(request):
# # #     if request.method == "POST":
# # #         accident_id = request.POST.get("id")
# # #         verified_real = request.POST.get("verified_real") == "true"
# # #         accident = get_object_or_404(AccidentEvent, pk=accident_id)
# # #         accident.verified = verified_real
# # #         accident.verified_by = request.user
# # #         accident.save()
# # #     return redirect("controller_dashboard")





















# import base64
# import json
# import io
# import os
# from PIL import Image
# import cv2
# import numpy as np
# from django.http import JsonResponse
# from django.shortcuts import render, redirect, get_object_or_404
# from django.views.decorators.csrf import ensure_csrf_cookie, csrf_exempt
# from django.contrib import messages
# from django.contrib.auth import logout as auth_logout
# from django.contrib.auth.models import User, Group
# from django.contrib.auth.decorators import user_passes_test, login_required
# from django.conf import settings
# # from datetime import timezone
# from django.utils import timezone
# from .models import Intersection, AccidentEvent, UserProfile
# from . import utils
# from roboflow import Roboflow
# from twilio.rest import Client


# # GLOBAL MODEL CACHE 👇
# rf_model = None

# def get_rf_model():
#     global rf_model
#     if rf_model is None:
#         print("🔄 Initializing Roboflow model... (one time only)")
#         rf = Roboflow(api_key="9Ha923CdSsjGvTbl85wH")
#         rf_project = rf.workspace().project("accident-detection-model")
#         rf_model = rf_project.version(2).model
#     return rf_model
# # ---------- Helpers ----------
# def base64_to_img(base64_str):
#     try:
#         header, data = base64_str.split(",", 1)
#         img_bytes = base64.b64decode(data)
#         img_array = np.frombuffer(img_bytes, np.uint8)
#         img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
#         return img
#     except:
#         return None

# def is_admin(user):
#     return user.is_authenticated and (user.groups.filter(name="Admin").exists() or user.is_superuser)

# def is_controller(user):
#     return user.is_authenticated and user.groups.filter(name="Controller").exists()

# @login_required
# def logout_view(request):
#     auth_logout(request)
#     return redirect("login")

# # ---------- Roboflow Model ----------




# # ---------- Accident Detection with SMS ----------
# @csrf_exempt
# def accident_detect(request):
#     if request.method == "POST":
#         try:
#             data = json.loads(request.body)
#             base64_img = data.get("image", "")
            
#             if not base64_img or "," not in base64_img:
#                 return JsonResponse({"error": "Invalid image"}, status=400)

#             frame = base64_to_img(base64_img)
#             if frame is None:
#                 return JsonResponse({"error": "Decode failed"}, status=400)

#             # YOLO Accident Detection
#             rf_model = get_rf_model()
#             result = rf_model.predict(frame, confidence=30, overlap=30).json()
#             predictions = result.get("predictions", [])
            
#             if not predictions:
#                 return JsonResponse({"accident": False})
            
#             # Get highest confidence
#             max_confidence = max([pred.get('confidence', 0) for pred in predictions])
            
#             # Create intersection if none exists
#             intersection, created = Intersection.objects.get_or_create(
#                 name="Main Junction",
#                 defaults={'location': 'Kolhapur City Center'}
#             )
            
#             # Save screenshot
#             pil_img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
#             timestamp = timezone.now().strftime('%Y%m%d_%H%M%S')
#             filename = f"accident_{timestamp}.jpg"
#             filepath = os.path.join(settings.MEDIA_ROOT, 'screenshots')
#             os.makedirs(filepath, exist_ok=True)
#             screenshot_path = os.path.join(filepath, filename)
#             pil_img.save(screenshot_path)
            
#             # Save accident event
#             accident_event = AccidentEvent.objects.create(
#                 intersection=intersection,
#                 confidence=max_confidence,
#                 screenshot=f'screenshots/{filename}'
#             )
            
#             # DECISION LOGIC
#             if max_confidence > 0.8:  # HIGH confidence → HOSPITAL
#                 accident_event.action_taken = 'hospital'
#                 accident_event.save()
#                 send_hospital_alert(accident_event)
#                 return JsonResponse({
#                     "accident": True, 
#                     "confidence": max_confidence,
#                     "action": "hospital_alert"
#                 })
#             else:  # LOW confidence → CONTROLLER
#                 accident_event.action_taken = 'controller'
#                 accident_event.save()
#                 send_controller_alert(accident_event)
#                 return JsonResponse({
#                     "accident": True, 
#                     "confidence": max_confidence,
#                     "action": "controller_verify"
#                 })
                
#         except Exception as e:
#             print(f"🚨 Save error: {e}")
#             return JsonResponse({'status': 'ok'})
    
#     return JsonResponse({"error": "Invalid request"}, status=400)

# def send_controller_alert(accident_event):
#     """Send SMS + Email to all controllers"""
#     controller_group = Group.objects.get(name="Controller")
#     controllers = User.objects.filter(groups=controller_group)
    
#     screenshot_url = f"{settings.DOMAIN_URL}/media/{accident_event.screenshot}"
#     verify_url = f"{settings.DOMAIN_URL}/verify-accident/{accident_event.id}/"
    
#     client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
    
#     for controller in controllers:
#         try:
#             profile = UserProfile.objects.get(user=controller)
#             phone = profile.phone_number
            
#             if phone:
#                 message = client.messages.create(
#                     body=f"🚨 ACCIDENT DETECTED\nConfidence: {accident_event.confidence:.1%}\nLocation: {accident_event.intersection.name}\nVerify: {verify_url}",
#                     from_=settings.TWILIO_PHONE_NUMBER,
#                     to=phone
#                 )
#         except:
#             pass  # Skip if no profile/phone

# def send_hospital_alert(accident_event):
#     """Send EMERGENCY SMS to hospitals"""
#     client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
    
#     screenshot_url = f"{settings.DOMAIN_URL}/media/{accident_event.screenshot}"
    
#     for hospital_phone in settings.HOSPITAL_NUMBERS:
#         client.messages.create(
#             body=f"🚑 EMERGENCY - MAJOR ACCIDENT CONFIRMED\nLocation: {accident_event.intersection.name}\nTime: {accident_event.timestamp}\nScreenshot: {screenshot_url}\nSend Ambulance IMMEDIATELY!",
#             from_=settings.TWILIO_PHONE_NUMBER,
#             to=hospital_phone
#         )

# # ---------- Controller Verification ----------
# @login_required
# @user_passes_test(is_controller)
# def verify_accident(request, accident_id):
#     accident = get_object_or_404(AccidentEvent, pk=accident_id)
    
#     if request.method == "POST":
#         verified_real = request.POST.get("verified_real") == "true"
#         accident.verified_real = verified_real
#         accident.status = 'verified' if verified_real else 'false'
#         accident.save()
#         messages.success(request, f"Accident {'confirmed' if verified_real else 'marked false'}.")
#         return redirect("controller_dashboard")
    
#     return render(request, "verify_accident.html", {"accident": accident})

# # ---------- Other views (unchanged) ----------
# @login_required
# @user_passes_test(is_admin)
# def manage_controllers(request):
#     controller_group, _ = Group.objects.get_or_create(name="Controller")
#     controllers = User.objects.filter(groups=controller_group)

#     if request.method == "POST":
#         action = request.POST.get("action")

#         if action == "add":
#             username = request.POST.get("username")
#             password = request.POST.get("password")
#             phone = request.POST.get("phone", "")
            
#             if not username or not password:
#                 messages.error(request, "Username and password required.")
#             elif User.objects.filter(username=username).exists():
#                 messages.error(request, "Username already exists.")
#             else:
#                 new_user = User.objects.create_user(username=username, password=password)
#                 controller_group.user_set.add(new_user)
                
#                 # Create profile with phone
#                 UserProfile.objects.get_or_create(
#                     user=new_user,
#                     defaults={'phone_number': phone}
#                 )
                
#                 messages.success(request, f"Controller '{username}' created.")
#         elif action == "delete":
#             user_id = request.POST.get("user_id")
#             try:
#                 user_to_delete = User.objects.get(id=user_id)
#                 if user_to_delete.groups.filter(name="Controller").exists():
#                     username = user_to_delete.username
#                     user_to_delete.delete()
#                     messages.success(request, f"Controller '{username}' deleted.")
#                 else:
#                     messages.error(request, "Selected user is not a Controller.")
#             except User.DoesNotExist:
#                 messages.error(request, "User not found.")
#         return redirect("manage_controllers")

#     return render(request, "manage_controllers.html", {"controllers": controllers})

# def receive_frame(request):
#     if request.method == "POST":
#         try:
#             data = json.loads(request.body.decode("utf-8"))
#             img_data = data.get("image", "")
#             lane_name = data.get("lane", "")

#             if not img_data or "," not in img_data or not lane_name:
#                 return JsonResponse({"error": "Invalid or missing image/lane data"}, status=400)

#             img_bytes = base64.b64decode(img_data.split(",")[1])
#             np_arr = np.frombuffer(img_bytes, np.uint8)
#             frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
#             if frame is None:
#                 return JsonResponse({"error": "Could not decode image"}, status=400)

#             result = utils.process_frame_for_lane(frame, lane_name)
#             return JsonResponse(result)
#         except Exception as e:
#             return JsonResponse({"error": str(e)}, status=500)
#     return JsonResponse({"error": "Invalid request"}, status=400)

# @login_required
# @user_passes_test(is_admin)
# @ensure_csrf_cookie
# def traffic_dashboard(request):
#     return render(request, "live.html")

# def about(request):
#     return render(request, "about.html")

# def home(request):
#     return render(request, "dashboard.html")

# @login_required
# @user_passes_test(is_admin)
# def admin_dashboard(request):
#     intersections = Intersection.objects.all()
#     controllers_count = User.objects.filter(groups__name="Controller").count()
#     pending_accidents = AccidentEvent.objects.filter(status='pending').count()
#     context = {
#         "intersections": intersections,
#         "controllers_count": controllers_count,
#         "pending_accidents": pending_accidents,
#     }
#     return render(request, "admin_dashboard.html", context)

# @login_required
# @user_passes_test(is_controller)
# def controller_dashboard(request):
#     pending_accidents = AccidentEvent.objects.filter(status='pending').order_by("-timestamp")
#     return render(request, "controller_dashboard.html", {"accident_events": pending_accidents})




# # import cv2
# # import base64
# # import numpy as np
# # from roboflow import Roboflow
# # from PIL import Image
# # import matplotlib.pyplot as plt

# # # YOUR EXACT MODEL SETUP
# # print("🚨 Loading Accident Detection Model...")
# # rf = Roboflow(api_key="9Ha923CdSsjGvTbl85wH")
# # project = rf.workspace().project("accident-detection-model")
# # model = project.version(2).model
# # print("✅ Model loaded!")

# # # Load YOUR test image
# # image_path = "test_image.jpg"  # PUT YOUR IMAGE HERE
# # frame = cv2.imread('images (1).jpg')
# # if frame is None:
# #     print("❌ Image not found! Create 'test_image.jpg' or use webcam")
# #     exit()

# # print(f"🧪 Testing image: {image_path}")

# # # EXACT SAME LOGIC as your Django code
# # result = model.predict(frame, confidence=30, overlap=30).json()
# # predictions = result.get("predictions", [])

# # # Django-style analysis
# # if predictions:
# #     max_confidence = max([pred.get('confidence', 0) for pred in predictions])
# #     print(f"🚨 ACCIDENT DETECTED!")
# #     print(f"Confidence: {max_confidence:.1%}")
# #     print(f"Action: {'🚑 HOSPITAL' if max_confidence > 0.8 else '👮 CONTROLLER'}")
    
# #     # Show predictions
# #     for pred in predictions[:5]:  # Top 5
# #         print(f"  - {pred['class']} ({pred['confidence']:.1%})")
# # else:
# #     print("✅ No accident detected")

# # # Visual results (SAME as Django)
# # annotated_image = result['image']
# # cv2.imshow("🚦 Accident Detection Results", annotated_image)
# # print("\n✅ Press any key to close...")
# # cv2.waitKey(0)
# # cv2.destroyAllWindows()

# # # Save screenshot (Django-style)
# # timestamp = "test"
# # pil_img = Image.fromarray(cv2.cvtColor(annotated_image, cv2.COLOR_BGR2RGB))
# # pil_img.save(f"accident_result_{timestamp}.jpg")
# # print("💾 Saved: accident_result_test.jpg")









# import base64
# import json
# import io
# import os
# from PIL import Image
# import cv2
# import numpy as np
# from django.http import JsonResponse
# from django.shortcuts import render, redirect, get_object_or_404
# from django.views.decorators.csrf import ensure_csrf_cookie, csrf_exempt
# from django.contrib import messages
# from django.contrib.auth import logout as auth_logout
# from django.contrib.auth.models import User, Group
# from django.contrib.auth.decorators import user_passes_test, login_required
# from django.conf import settings
# from django.utils import timezone
# from .models import Intersection, AccidentEvent, UserProfile
# from . import utils
# from roboflow import Roboflow
# from twilio.rest import Client
# import supervision as sv
# import requests
# from django.core.mail import EmailMultiAlternatives
# from django.template.loader import render_to_string
# from django.utils.html import strip_tags

# # GLOBAL MODEL CACHE - SUPERVISION ANNOTATORS

# # GLOBAL MODEL CACHE - SUPERVISION
# rf_model = None

# # SAFE annotators (compatible with 0.19+)
# box_annotator = sv.BoundingBoxAnnotator(thickness=2)
# label_annotator = sv.LabelAnnotator(text_thickness=1, text_scale=0.5)

# def send_fast2sms(phone_numbers, message):
#     """Send SMS via Fast2SMS Quick Route (NO DLT)"""
#     url = "https://www.fast2sms.com/dev/bulkV2"
    
#     data = {
#         'authorization': settings.FAST2SMS_API_KEY,
#         'sender_id': 'FSTSMS',      # Auto numeric ID
#         'message': message,
#         'route': 'q',               # Quick SMS (NO DLT!)
#         'numbers': ','.join(phone_numbers)  # 9876543210,9123456789
#     }
    
#     try:
#         response = requests.post(url, data=data)
#         print(f"🚨 Fast2SMS Response: {response.text}")
#         return response.status_code == 200
#     except Exception as e:
#         print(f"🚨 SMS Error: {e}")
#         return False

# def get_rf_model():
#     global rf_model
#     if rf_model is None:
#         print("🔄 Initializing car-accident-f2omk v4 model...")
#         rf = Roboflow(api_key="9Ha923CdSsjGvTbl85wH")
#         rf_project = rf.workspace().project("car-accident-f2omk")
#         rf_model = rf_project.version(4).model
#         print("✅ Model loaded successfully!")
#     return rf_model

# # ---------- Helpers ----------
# def base64_to_img(base64_str):
#     try:
#         header, data = base64_str.split(",", 1)
#         img_bytes = base64.b64decode(data)
#         img_array = np.frombuffer(img_bytes, np.uint8)
#         img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
#         return img
#     except:
#         return None

# def is_admin(user):
#     return user.is_authenticated and (user.groups.filter(name="Admin").exists() or user.is_superuser)

# def is_controller(user):
#     return user.is_authenticated and user.groups.filter(name="Controller").exists()

# @login_required
# def logout_view(request):
#     auth_logout(request)
#     return redirect("login")

# # ---------- SUPERVISION ACCIDENT DETECTION ----------
# @csrf_exempt
# def accident_detect(request):
#     if request.method == "POST":
#         try:
#             data = json.loads(request.body)
#             base64_img = data.get("image", "")
            
#             if not base64_img or "," not in base64_img:
#                 return JsonResponse({"error": "Invalid image"}, status=400)

#             frame = base64_to_img(base64_img)
#             if frame is None:
#                 return JsonResponse({"error": "Decode failed"}, status=400)

#             # CREATE SCREENSHOT FOLDER
#             screenshot_dir = os.path.join(settings.MEDIA_ROOT, 'screenshots')
#             os.makedirs(screenshot_dir, exist_ok=True)
            
#             # SAVE RAW SCREENSHOT
#             timestamp = timezone.now().strftime('%Y%m%d_%H%M%S')
#             ss_filename = f"ss_{timestamp}.jpg"
#             ss_path = os.path.join(screenshot_dir, ss_filename)
#             cv2.imwrite(ss_path, frame)
            
#             # ROBOFLOW PREDICTION
#             model = get_rf_model()
#             result = model.predict(ss_path, confidence=40, overlap=30).json()
#             predictions = result.get("predictions", [])
            

#             if predictions:
#                 # Extract bounding boxes, classes, confidences manually
#                 xyxy = []
#                 confidence = []
#                 class_id = []
                
#                 for i, pred in enumerate(predictions):
#                     x, y, w, h = pred['x'], pred['y'], pred['width'], pred['height']
#                     x1, y1 = x - w/2, y - h/2
#                     x2, y2 = x + w/2, y + h/2
#                     xyxy.append([x1, y1, x2, y2])
#                     confidence.append(pred['confidence'])
#                     class_id.append(i)  # Simple class indexing
                
#                 detections = sv.Detections(
#                     xyxy=np.array(xyxy),
#                     confidence=np.array(confidence),
#                     class_id=np.array(class_id)
#                 )
#                 labels = [pred['class'] for pred in predictions]
#             else:
#                 detections = sv.Detections.empty()
#                 labels = []
            

#             # SUPERVISION ANNOTATIONS
#             annotated_frame = box_annotator.annotate(
#                 scene=frame.copy(),
#                 detections=detections
#             )

#             annotated_frame = label_annotator.annotate(
#                 scene=annotated_frame,
#                 detections=detections,
#                 labels=labels
#             )
            
#             # Save annotated image
#             annotated_filename = f"annotated_{ss_filename}"
#             annotated_path = os.path.join(screenshot_dir, annotated_filename)
#             cv2.imwrite(annotated_path, annotated_frame)
            
#             # Accident analysis
#             accidents = [p for p in predictions if 'accident' in p['class'].lower()]
#             max_confidence = max([p.get('confidence', 0) for p in predictions]) if predictions else 0
            
#             if max_confidence >= 0.3:
#             # Database save
#                 intersection, created = Intersection.objects.get_or_create(
#                     name="Main Junction", defaults={'location': 'Kolhapur City Center'}
#                 )
#                 accident_event = AccidentEvent.objects.create(
#                     intersection=intersection, confidence=max_confidence,
#                     screenshot=f'screenshots/{ss_filename}'
#                 )
            
#                 # Decision logic
#                 if max_confidence > 0.8 and accidents:
#                     accident_event.action_taken = 'hospital'
#                     accident_event.status = 'hospital_alerted'
#                     accident_event.save()
#                     send_hospital_alert(accident_event)
#                     action = "hospital_alert"
#                 elif predictions:
#                     accident_event.action_taken = 'controller'
#                     accident_event.status = 'pending'
#                     accident_event.save()
#                     send_controller_alert(accident_event)
#                     action = "controller_verify"
#                 else:
#                     action = "monitoring"
#             else:
#                 # Below 30% - NO DB save, NO alerts
#                 action = "ignore_low_confidence"
            
#             return JsonResponse({
#                 "accident": bool(accidents),
#                 "confidence": float(max_confidence),
#                 "action": action,
#                 "predictions": predictions,
#                 "screenshot": f'screenshots/{ss_filename}',
#                 "annotated": f'screenshots/{annotated_filename}',
#                 "total_objects": len(predictions),
#                 "classes": list(set([p['class'] for p in predictions]))
#             })
            
#         except Exception as e:
#             print(f"🚨 Error: {e}")
#             import traceback
#             traceback.print_exc()
#             return JsonResponse({"accident": False})
    
#     return JsonResponse({"error": "POST only"}, status=400)


# # ---------- SMS Alerts ----------
# def send_controller_alert(accident_event):
#     try:
#         controller_group = Group.objects.get(name="Controller")
#         controllers = User.objects.filter(groups=controller_group)
#         screenshot_url = f"{getattr(settings, 'DOMAIN_URL', 'http://127.0.0.1:8000')}/media/{accident_event.screenshot}"
#         phones = []
#         for controller in controllers:
#             try:
#                 profile = UserProfile.objects.get(user=controller)
#                 if profile.phone_number:
#                     phone = profile.phone_number[3:]  # +919876543210 → 9876543210
#                     phones.append(phone)
#             except:
#                 pass
#     except:
#         pass

# def send_hospital_alert(accident_event):
#     try:
#         screenshot_url = f"{getattr(settings, 'DOMAIN_URL', 'http://127.0.0.1:8000')}/media/{accident_event.screenshot}"
#         phones = getattr(settings, 'TEST_PHONES', [])
        
#         message = f"🚑 EMERGENCY ACCIDENT\nLocation: Main Junction\nScreenshot: {screenshot_url}"
#         send_fast2sms(phones, message)
#     except Exception as e:
#         print(f"Hospital alert failed: {e}")

# # ---------- Controller Verification ----------
# @login_required
# @user_passes_test(is_controller)
# def verify_accident(request, accident_id):
#     accident = get_object_or_404(AccidentEvent, pk=accident_id)
#     if request.method == "POST":
#         verified_real = request.POST.get("verified_real") == "true"
#         accident.verified_real = verified_real
#         accident.status = 'verified' if verified_real else 'false'
#         accident.save()
#         messages.success(request, f"Accident {'confirmed' if verified_real else 'marked false'}.")
#         return redirect("controller_dashboard")
#     # return render(request, "verify_accident.html", {"accident": accident})
#     # JUST CHANGE THIS ONE LINE:
#     return redirect("controller_dashboard")  # Instead of render()


# # ---------- Controller Management ----------
# @login_required
# @user_passes_test(is_admin)
# def manage_controllers(request):
#     controller_group, _ = Group.objects.get_or_create(name="Controller")
#     controllers = User.objects.filter(groups=controller_group)
    
#     if request.method == "POST":
#         action = request.POST.get("action")
#         if action == "add":
#             username = request.POST.get("username")
#             password = request.POST.get("password")
#             phone = request.POST.get("phone", "")
#             if not username or not password:
#                 messages.error(request, "Username and password required.")
#             elif User.objects.filter(username=username).exists():
#                 messages.error(request, "Username already exists.")
#             else:
#                 new_user = User.objects.create_user(username=username, password=password)
#                 controller_group.user_set.add(new_user)
#                 UserProfile.objects.get_or_create(user=new_user, defaults={'phone_number': phone})
#                 messages.success(request, f"Controller '{username}' created.")
#         elif action == "delete":
#             user_id = request.POST.get("user_id")
#             try:
#                 user_to_delete = User.objects.get(id=user_id)
#                 if user_to_delete.groups.filter(name="Controller").exists():
#                     username = user_to_delete.username
#                     user_to_delete.delete()
#                     messages.success(request, f"Controller '{username}' deleted.")
#                 else:
#                     messages.error(request, "Not a Controller.")
#             except User.DoesNotExist:
#                 messages.error(request, "User not found.")
#         return redirect("manage_controllers")
    
#     return render(request, "manage_controllers.html", {"controllers": controllers})

# # ---------- Lane Processing ----------
# def receive_frame(request):
#     if request.method == "POST":
#         try:
#             data = json.loads(request.body.decode("utf-8"))
#             img_data = data.get("image", "")
#             lane_name = data.get("lane", "")
            
#             if not img_data or "," not in img_data or not lane_name:
#                 return JsonResponse({"error": "Invalid data"}, status=400)
            
#             img_bytes = base64.b64decode(img_data.split(",")[1])
#             np_arr = np.frombuffer(img_bytes, np.uint8)
#             frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
#             if frame is None:
#                 return JsonResponse({"error": "Decode failed"}, status=400)
            
#             result = utils.process_frame_for_lane(frame, lane_name)
#             return JsonResponse(result)
#         except Exception as e:
#             return JsonResponse({"error": str(e)}, status=500)
#     return JsonResponse({"error": "POST only"}, status=400)

# # ---------- Dashboard Views ----------
# @login_required
# @user_passes_test(is_admin)
# @ensure_csrf_cookie
# def traffic_dashboard(request):
#     return render(request, "live.html")

# def about(request):
#     return render(request, "about.html")

# def home(request):
#     return render(request, "dashboard.html")

# @login_required
# @user_passes_test(is_admin)
# def admin_dashboard(request):
#     intersections = Intersection.objects.all()
#     controllers_count = User.objects.filter(groups__name="Controller").count()
#     pending_accidents = AccidentEvent.objects.filter(status='pending').count()
#     context = {
#         "intersections": intersections,
#         "controllers_count": controllers_count,
#         "pending_accidents": pending_accidents,
#     }
#     return render(request, "admin_dashboard.html", context)

# # @login_required
# # @user_passes_test(is_controller)
# # def controller_dashboard(request):
# #     pending_accidents = AccidentEvent.objects.filter(status='pending').order_by("-timestamp")
# #     return render(request, "controller_dashboard.html", {"accident_events": pending_accidents})

# @login_required
# @user_passes_test(is_controller)
# def controller_dashboard(request):
#     accident_events = AccidentEvent.objects.filter(
#         status__in=['pending', 'hospital_alerted']
#     ).select_related('intersection').order_by('-timestamp')[:12]
    
#     context = {
#         'accident_events': accident_events,
#         'total_events': accident_events.count(),
#         'hospital_alerted_count': accident_events.filter(status='hospital_alerted').count(),
#         'pending_count': accident_events.filter(status='pending').count(),
#         'verified_count': AccidentEvent.objects.filter(
#             status='verified', timestamp__date=today
#         ).count()
#     }
#     return render(request, 'controller_dashboard.html', context)








import base64
import json
import io
import os
from PIL import Image
import cv2
import numpy as np
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.csrf import ensure_csrf_cookie, csrf_exempt
from django.contrib import messages
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.models import User, Group
from django.contrib.auth.decorators import user_passes_test, login_required
from django.conf import settings
from django.utils import timezone
from datetime import date
from .models import Intersection, AccidentEvent, UserProfile
from . import utils
from roboflow import Roboflow
import supervision as sv
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from traffic.models import AccidentEvent, Intersection

# GLOBAL MODEL CACHE
rf_model = None
box_annotator = sv.BoundingBoxAnnotator(thickness=2)
label_annotator = sv.LabelAnnotator(text_thickness=1, text_scale=0.5)



def send_hospital_email(accident_event, status="AUTO-DETECTED"):
    """🚨 Hospital emergency alert (single function for both paths)"""
    try:
        domain_url = getattr(settings, 'DOMAIN_URL', 'http://127.0.0.1:8000')
        screenshot_url = f"{domain_url}{accident_event.screenshot.url}" if accident_event.screenshot else ""
        dashboard_url = f"{domain_url}/controller-dashboard/"
        
        subject = f"🚨 EMERGENCY ACCIDENT #{accident_event.id} - {status}"
        
        html_content = render_to_string('email/hospital_alert.html', {
            'accident': accident_event,
            'screenshot_url': screenshot_url,
            'dashboard_url': dashboard_url,
            'status': status
        })
        
        text_content = strip_tags(html_content)
        
        email = EmailMultiAlternatives(
            subject, 
            f"EMERGENCY ACCIDENT #{accident_event.id}\nConfidence: {accident_event.confidence:.1%}\nLocation: {accident_event.intersection.name}",
            settings.EMAIL_HOST_USER,
            getattr(settings, 'HOSPITAL_EMAILS', [])
        )
        email.attach_alternative(html_content, "text/html")
        email.send(fail_silently=False)
        print(f"✅ Hospital email sent for accident #{accident_event.id}")
        return True
    except Exception as e:
        print(f"❌ Hospital email failed: {e}")
        return False

def get_rf_model():
    global rf_model
    if rf_model is None:
        print("🔄 Initializing car-accident-f2omk v4 model...")
        rf = Roboflow(api_key="9Ha923CdSsjGvTbl85wH")
        rf_project = rf.workspace().project("car-accident-f2omk")
        rf_model = rf_project.version(4).model
        print("✅ Model loaded successfully!")
    return rf_model

# ---------- Helpers ----------
def base64_to_img(base64_str):
    try:
        header, data = base64_str.split(",", 1)
        img_bytes = base64.b64decode(data)
        img_array = np.frombuffer(img_bytes, np.uint8)
        img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
        return img
    except:
        return None

def is_admin(user):
    return user.is_authenticated and (user.groups.filter(name="Admin").exists() or user.is_superuser)

def is_controller(user):
    return user.is_authenticated and user.groups.filter(name="Controller").exists()

@login_required
def logout_view(request):
    auth_logout(request)
    return redirect("login")

# ---------- SUPERVISION ACCIDENT DETECTION ----------
@csrf_exempt
def accident_detect(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            base64_img = data.get("image", "")
            
            if not base64_img or "," not in base64_img:
                return JsonResponse({"error": "Invalid image"}, status=400)

            frame = base64_to_img(base64_img)
            if frame is None:
                return JsonResponse({"error": "Decode failed"}, status=400)

            # CREATE SCREENSHOT FOLDER
            screenshot_dir = os.path.join(settings.MEDIA_ROOT, 'screenshots')
            os.makedirs(screenshot_dir, exist_ok=True)
            
            # SAVE RAW SCREENSHOT
            timestamp = timezone.now().strftime('%Y%m%d_%H%M%S')
            ss_filename = f"ss_{timestamp}.jpg"
            ss_path = os.path.join(screenshot_dir, ss_filename)
            cv2.imwrite(ss_path, frame)
            
            # ROBOFLOW PREDICTION
            model = get_rf_model()
            result = model.predict(ss_path, confidence=40, overlap=30).json()
            predictions = result.get("predictions", [])
            
            if predictions:
                xyxy = []
                confidence = []
                class_id = []
                
                for i, pred in enumerate(predictions):
                    x, y, w, h = pred['x'], pred['y'], pred['width'], pred['height']
                    x1, y1 = x - w/2, y - h/2
                    x2, y2 = x + w/2, y + h/2
                    xyxy.append([x1, y1, x2, y2])
                    confidence.append(pred['confidence'])
                    class_id.append(i)
                
                detections = sv.Detections(
                    xyxy=np.array(xyxy),
                    confidence=np.array(confidence),
                    class_id=np.array(class_id)
                )
                labels = [pred['class'] for pred in predictions]
            else:
                detections = sv.Detections.empty()
                labels = []
            
            # SUPERVISION ANNOTATIONS
            annotated_frame = box_annotator.annotate(scene=frame.copy(), detections=detections)
            annotated_frame = label_annotator.annotate(scene=annotated_frame, detections=detections, labels=labels)
            
            # Save annotated image
            annotated_filename = f"annotated_{ss_filename}"
            annotated_path = os.path.join(screenshot_dir, annotated_filename)
            cv2.imwrite(annotated_path, annotated_frame)
            
            # Accident analysis
            accidents = [p for p in predictions if 'accident' in p['class'].lower()]
            max_confidence = max([p.get('confidence', 0) for p in predictions]) if predictions else 0
            
            if max_confidence >= 0.3:
                # Database save
                intersection, created = Intersection.objects.get_or_create(
                    name="Main Junction", defaults={'location': 'Kolhapur City Center'}
                )
                accident_event = AccidentEvent.objects.create(
                    intersection=intersection, 
                    confidence=max_confidence,
                    screenshot=f'screenshots/{ss_filename}'
                )
                
                # ✅ YOUR LOGIC: NO CONTROLLER EMAILS
                if max_confidence > 0.8 and accidents:
                    # PATH 1: 80%+ → HOSPITAL DIRECT
                    accident_event.action_taken = 'hospital_direct'
                    accident_event.status = 'hospital_alerted'
                    accident_event.save()
                    send_hospital_email(accident_event, "AUTO-DETECTED (80%+ confidence)")
                    action = "hospital_direct"
                else:
                    # PATH 2: 30-80% → DASHBOARD ONLY
                    accident_event.action_taken = 'controller_pending'
                    accident_event.status = 'pending'
                    accident_event.save()
                    action = "controller_verify"
            else:
                action = "ignore_low_confidence"
            
            return JsonResponse({
                "accident": bool(accidents),
                "confidence": float(max_confidence),
                "action": action,
                "predictions": predictions,
                "screenshot": f'screenshots/{ss_filename}',
                "annotated": f'screenshots/{annotated_filename}',
                "total_objects": len(predictions),
                "classes": list(set([p['class'] for p in predictions]))
            })
            
        except Exception as e:
            print(f"🚨 Error: {e}")
            import traceback
            traceback.print_exc()
            return JsonResponse({"accident": False})
    
    return JsonResponse({"error": "POST only"}, status=400)

# ---------- Controller Verification → Hospital Email ----------
@login_required
@user_passes_test(is_controller)
def verify_accident(request, accident_id):
    accident = get_object_or_404(AccidentEvent, pk=accident_id)
    if request.method == "POST":
        verified_real = request.POST.get("verified_real") == "true"
        
        if verified_real:
            accident.status = 'verified'
            accident.verified_real = True
            accident.action_taken = 'hospital_after_controller'
            send_hospital_email(accident, f"VERIFIED BY CONTROLLER ({accident.confidence:.1%} confidence)")
            messages.success(request, f"✅ Accident #{accident.id} verified - Hospital alerted!")
        else:
            accident.status = 'false_alarm'
            accident.verified_real = False
            messages.info(request, f"❌ Accident #{accident.id} marked as false alarm")
        
        accident.save()
        return redirect("controller_dashboard")
    
    return redirect("controller_dashboard")

# ---------- Controller Dashboard ----------
@login_required
@user_passes_test(is_controller)
def controller_dashboard(request):
    today = date.today()
    
    # SEPARATE COUNT QUERIES (no slicing)
    hospital_alerted_count = AccidentEvent.objects.filter(status='hospital_alerted').count()
    pending_count = AccidentEvent.objects.filter(status='pending').count()
    verified_count = AccidentEvent.objects.filter(status='verified', timestamp__date=today).count()
    
    # DISPLAY QUERY (sliced)
    accident_events = AccidentEvent.objects.filter(
        status__in=['pending', 'hospital_alerted']
    ).select_related('intersection').order_by('-timestamp')[:12]
    
    context = {
        'accident_events': accident_events,
        'total_events': len(accident_events),
        'hospital_alerted_count': hospital_alerted_count,
        'pending_count': pending_count,
        'verified_count': verified_count
    }
    return render(request, 'controller_dashboard.html', context)


# ---------- Admin Dashboard ----------
@login_required
@user_passes_test(is_admin)  # Your admin decorator
def admin_dashboard(request):
    # REAL DATA QUERIES
    total_intersections = Intersection.objects.count()
    controllers_count = User.objects.filter(is_staff=True).count()
    pending_accidents = AccidentEvent.objects.filter(status='pending').count()
    
    # All intersections for table
    intersections = Intersection.objects.all()
    
    context = {
        'intersections': intersections,
        'intersections_count': total_intersections,  # Template uses {{ intersections.count }}
        'controllers_count': controllers_count,
        'pending_accidents': pending_accidents,
    }
    return render(request, 'admin_dashboard.html', context)


# ---------- Controller Management ----------
@login_required
@user_passes_test(is_admin)
def manage_controllers(request):
    controller_group, _ = Group.objects.get_or_create(name="Controller")
    controllers = User.objects.filter(groups=controller_group)
    
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "add":
            username = request.POST.get("username")
            password = request.POST.get("password")
            phone = request.POST.get("phone", "")
            if not username or not password:
                messages.error(request, "Username and password required.")
            elif User.objects.filter(username=username).exists():
                messages.error(request, "Username already exists.")
            else:
                new_user = User.objects.create_user(username=username, password=password)
                controller_group.user_set.add(new_user)
                UserProfile.objects.get_or_create(user=new_user, defaults={'phone_number': phone})
                messages.success(request, f"Controller '{username}' created.")
        elif action == "delete":
            user_id = request.POST.get("user_id")
            try:
                user_to_delete = User.objects.get(id=user_id)
                if user_to_delete.groups.filter(name="Controller").exists():
                    username = user_to_delete.username
                    user_to_delete.delete()
                    messages.success(request, f"Controller '{username}' deleted.")
                else:
                    messages.error(request, "Not a Controller.")
            except User.DoesNotExist:
                messages.error(request, "User not found.")
        return redirect("manage_controllers")
    
    return render(request, "manage_controllers.html", {"controllers": controllers})

# ---------- Other Views ----------
@login_required
@user_passes_test(is_admin)
@ensure_csrf_cookie
def traffic_dashboard(request):
    return render(request, "live.html")

def about(request):
    return render(request, "about.html")

def home(request):
    return render(request, "dashboard.html")

# ---------- Lane Processing ----------
def receive_frame(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body.decode("utf-8"))
            img_data = data.get("image", "")
            lane_name = data.get("lane", "")
            
            if not img_data or "," not in img_data or not lane_name:
                return JsonResponse({"error": "Invalid data"}, status=400)
            
            img_bytes = base64.b64decode(img_data.split(",")[1])
            np_arr = np.frombuffer(img_bytes, np.uint8)
            frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
            if frame is None:
                return JsonResponse({"error": "Decode failed"}, status=400)
            
            result = utils.process_frame_for_lane(frame, lane_name)
            return JsonResponse(result)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
    return JsonResponse({"error": "POST only"}, status=400)
