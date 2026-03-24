import os
from django.shortcuts import render, redirect
from django.contrib import messages
from django.conf import settings
from django.http import StreamingHttpResponse

from .models import UserRegistrationModel, UserImagePredictinModel
from .forms import UserRegistrationForm
from .ml_model import predict_stress
from .camera import VideoCamera


# HOME
def index(request):
    return render(request, "index.html")


# USER REGISTER
def UserRegisterActions(request):

    if request.method == "POST":

        form = UserRegistrationForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, "Registration Successful")
            return redirect("UserLogin")

    else:
        form = UserRegistrationForm()

    return render(request, "users/UserRegistrations.html", {"form": form})


# USER LOGIN
def UserLoginCheck(request):

    if request.method == "POST":

        loginid = request.POST.get("loginname")
        password = request.POST.get("pswd")

        try:
            user = UserRegistrationModel.objects.get(loginid=loginid, password=password)

            if user.status != "active":
                messages.error(request, "Your account is not activated by admin.")
                return redirect("UserLogin")

            request.session["user_id"] = user.id
            request.session["user_name"] = user.name

            return redirect("UserHome")

        except:
            messages.error(request, "Invalid Login Details")
            return redirect("UserLogin")

    return render(request, "users/UserLogin.html")


# USER HOME
def UserHome(request):

    if "user_id" not in request.session:
        return redirect("UserLogin")

    return render(request, "users/UserHome.html")


# LOGOUT
def UserLogout(request):

    request.session.flush()
    return redirect("index")


# IMAGE UPLOAD FORM
def UploadImageForm(request):

    if "user_id" not in request.session:
        return redirect("UserLogin")

    user = UserRegistrationModel.objects.get(id=request.session["user_id"])

    data = UserImagePredictinModel.objects.filter(user=user).order_by("-id")

    return render(request, "users/UserImageUploadForm.html", {"data": data})


# IMAGE UPLOAD ACTION
def UploadImageAction(request):

    if "user_id" not in request.session:
        return redirect("UserLogin")

    if request.method == "POST":

        image = request.FILES.get("file")

        user = UserRegistrationModel.objects.get(id=request.session["user_id"])

        obj = UserImagePredictinModel.objects.create(
            user=user,
            image=image,
            prediction="Processing"
        )

        image_path = os.path.join(settings.MEDIA_ROOT, str(obj.image))

        prediction = predict_stress(image_path)

        obj.prediction = prediction
        obj.save()

        messages.success(request, "Prediction Completed")

        return redirect("UploadImageForm")

    return redirect("UploadImageForm")


# EMOTION PAGE
def UserEmotionsDetect(request):

    if "user_id" not in request.session:
        return redirect("UserLogin")

    return render(request, "users/UserEmotionsDetect.html")


# LIVE CAMERA PAGE
def UserLiveCameDetect(request):

    if "user_id" not in request.session:
        return redirect("UserLogin")

    return render(request, "users/UserLiveHome.html")


# CAMERA STREAM
def gen(camera):

    while True:

        frame = camera.get_frame()

        if frame is None:
            continue

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n\r\n')


def video_feed(request):

    return StreamingHttpResponse(
        gen(VideoCamera()),
        content_type='multipart/x-mixed-replace; boundary=frame'
    )


# KERAS MODEL PAGE
def UserKerasModel(request):

    if "user_id" not in request.session:
        return redirect("UserLogin")

    return render(request, "users/UserKerasModel.html")


# KNN RESULTS (FIXED)
def UserKnnResults(request):

    if "user_id" not in request.session:
        return redirect("UserLogin")

    import pandas as pd
    from sklearn.model_selection import train_test_split
    from sklearn.neighbors import KNeighborsClassifier
    from sklearn.metrics import accuracy_score, confusion_matrix, precision_score

    # Sample dataset (replace with your dataset if available)
    data = {
        "stress": [1,2,3,2,1,3,2,1,2,3],
        "sleep": [6,5,3,7,8,2,5,6,4,3],
        "workload": [7,8,9,5,4,9,6,5,7,8],
        "result": [0,1,1,0,0,1,0,0,1,1]
    }

    df = pd.DataFrame(data)

    X = df[['stress','sleep','workload']]
    y = df['result']

    X_train,X_test,y_train,y_test = train_test_split(X,y,test_size=0.3,random_state=42)

    model = KNeighborsClassifier(n_neighbors=3)
    model.fit(X_train,y_train)

    y_pred = model.predict(X_test)

    accuracy = round(accuracy_score(y_test,y_pred)*100,2)

    cm = confusion_matrix(y_test,y_pred)

    precision = round(precision_score(y_test,y_pred)*100,2)

    classificationerror = round(100-accuracy,2)

    sensitivity = round((cm[1][1]/(cm[1][1]+cm[1][0]))*100,2) if (cm[1][1]+cm[1][0])!=0 else 0

    Specificity = round((cm[0][0]/(cm[0][0]+cm[0][1]))*100,2) if (cm[0][0]+cm[0][1])!=0 else 0

    fsp = round(100-Specificity,2)

    table = df.to_html()

    return render(request,"users/UserKnnResults.html",{
        "accuracy":accuracy,
        "classificationerror":classificationerror,
        "sensitivity":sensitivity,
        "Specificity":Specificity,
        "fsp":fsp,
        "precision":precision,
        "data":table
    })