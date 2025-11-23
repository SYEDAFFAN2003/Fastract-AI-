# Create your views here.
from django.shortcuts import render, HttpResponse
from django.contrib import messages
from .forms import UserRegistrationForm
from .models import UserRegistrationModel
from django.conf import settings

import numpy as np
import pandas as pd
import os


# Create your views here.
def UserRegisterActions(request):
    if request.method == 'POST':
        # UserRegistrationModel.objects.all().delete()
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            print('Data is Valid')
            skda = form.cleaned_data['skda']
            print("Milli Seconds:", skda)
            form.save()
            messages.success(request, 'You have been successfully registered')
            form = UserRegistrationForm()
            return render(request, 'UserRegistrations.html', {'form': form, 'skda': skda})
        else:
            messages.success(request, 'Email or Mobile Already Existed')
            print("Invalid form")
    else:
        form = UserRegistrationForm()
    return render(request, 'UserRegistrations.html', {'form': form})


def UserLoginCheck(request):
    if request.method == "POST":
        loginid = request.POST.get('loginid')
        pswd = request.POST.get('pswd')
        print("Login ID = ", loginid, ' Password = ', pswd)
        try:
            check = UserRegistrationModel.objects.get(loginid=loginid, password=pswd)
            status = check.status
            print('Status is = ', status)
            if status == "activated":
                request.session['id'] = check.id
                request.session['loggeduser'] = check.name
                request.session['loginid'] = loginid
                request.session['email'] = check.email
                print("User id At", check.id, status)
                return render(request, 'users/UserHomePage.html', {})
            else:
                messages.success(request, 'Your Account Not at activated')
                return render(request, 'UserLogin.html')
        except Exception as e:
            print('Exception is ', str(e))
            pass
        messages.success(request, 'Invalid Login id and password')
    return render(request, 'UserLogin.html', {})


def UserHome(request):
    return render(request, 'users/UserHomePage.html', {})


def DatasetView(request):
    path = os.path.join(settings.MEDIA_ROOT, 'oversampled_dataset.csv')
    df = pd.read_csv(path ,nrows=100)
    df = df.to_html(index=False)
    return render(request, 'users/viewdataset.html', {'data': df})

from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
import pandas as pd
from sklearn.model_selection import train_test_split
import matplotlib.pyplot as plt



path = os.path.join(settings.MEDIA_ROOT, 'oversampled_dataset.csv')


def UserClassification(request):
    df = pd.read_csv(path, nrows=100000)
    df['narrative'].fillna("No tweet available", inplace=True)

    # Plotting bar graph
    import matplotlib.pyplot as plt

    plt.figure(figsize=(12, 6))  # Adjust the width and height as needed
    df['product'].value_counts().plot(kind='bar')
    
    plt.xlabel('Categories')
    plt.ylabel('Counts')
    plt.title('Bar Plot of Column')
    
    plt.xticks(rotation=45)  # Rotate x-axis labels for better visibility (optional)
    plt.tight_layout()  # Adjusts layout to fit everything properly
    plt.show()


    # Splitting dataset
    X = df['narrative']
    y = df['product']    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Model Pipeline
    pipeline = Pipeline([
        ('vectorizer', TfidfVectorizer()),
        ('classifier', LogisticRegression())
    ])

    # Train the model
    pipeline.fit(X_train, y_train)
    y_pred = pipeline.predict(X_test)

    # Metrics
    accuracy = accuracy_score(y_test, y_pred)
    report = classification_report(y_test, y_pred, output_dict=True)

    # Extracting precision, recall, and f1-score for the average
    precision = report['weighted avg']['precision']
    recall = report['weighted avg']['recall']
    f1_score = report['weighted avg']['f1-score']

    return render(request, 'users/results.html', {
        'accuracy': accuracy,
        'precision': precision,
        'recall': recall,
        'f1_score': f1_score
    }) 
    
import joblib
   
def predication(request):   
    if request.method=='POST':
        tweets = request.POST.get('tweets')
        df = pd.read_csv(path,nrows=100000)
        df['narrative'].fillna("No tweet available", inplace=True)
        import matplotlib.pyplot as plt
        df['product'].value_counts().plot(kind='bar')
        # plt.xlabel('Categories')
        # plt.ylabel('Counts')
        # plt.title('bar Plot of Column')    
        # plt.show()
        X = df['narrative']
        y = df['product']    
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        pipeline = Pipeline([
            ('vectorizer', TfidfVectorizer()),
            ('classifier', LogisticRegression())
        ])
        # Train the model
        pipeline.fit(X_train, y_train)
        y_pred = pipeline.predict(X_test)
        # # Load the saved model
        # model_path = os.path.join(settings.MEDIA_ROOT, 'trained_model.pkl')
        # model = joblib.load(model_path)        
        # predictions = model.predict([tweets])
        # print('output label---->',predictions)    
        predictions = pipeline.predict([tweets])
        print('output label--->',predictions)           
        return render(request, "users/UserChangePassword.html", {'predictions':predictions})
    else:
        return render(request, 'users/UserChangePassword.html', {})  
        
