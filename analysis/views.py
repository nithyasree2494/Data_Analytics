
import os
import io
import base64

import pandas as pd
import numpy as np

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from django.shortcuts import render, redirect
from django.conf import settings
from django.core.files.storage import FileSystemStorage


# 1. HOME PAGE AND UPLOAD

def home(request):

    if request.method == 'POST':

        file = request.FILES.get('csv_file')

        if file:

            fs = FileSystemStorage(location=settings.MEDIA_ROOT)

            filename = fs.save(file.name, file)

            request.session['csv_file'] = filename

            request.session.modified = True

        return redirect('home')

    filename = request.session.get('csv_file')

    return render(request, 'home.html', {
        'filename': filename
    })


# 2. READ CSV FILE

def read_csv(request):

    filename = request.session.get('csv_file')

    if not filename:
        return None

    path = os.path.join(settings.MEDIA_ROOT, filename)

    if not os.path.exists(path):
        return None

    df = pd.read_csv(path)

    return df


# 3. PANDAS PAGE

def pandas_page(request):

    df = read_csv(request)

    if df is None:
        return redirect('home')

    result = None

    operation = request.GET.get('operation')

    if operation == 'display':

        result = df.to_html(index=False)

    elif operation == 'head':

        result = df.head().to_html(index=False)

    elif operation == 'tail':

        result = df.tail().to_html(index=False)

    elif operation == 'shape':

        result = str(df.shape)

    elif operation == 'columns':

        result = str(df.columns.tolist())

    elif operation == 'describe':

        result = df.describe().to_html()

    return render(request, 'pandas.html', {
        'result': result
    })


# 4. NUMPY PAGE

def numpy_page(request):

    df = read_csv(request)

    if df is None:
        return redirect('home')

    columns = df.columns.tolist()

    result = None

    column = request.GET.get('column')

    operation = request.GET.get('operation')

    if column in columns:

        numbers = pd.to_numeric(
            df[column],
            errors='coerce'
        ).dropna().to_numpy()

        if len(numbers) > 0:

            if operation == 'array':

                result = str(numbers)

            elif operation == 'sum':

                result = str(np.sum(numbers))

            elif operation == 'average':

                result = str(np.mean(numbers))

            elif operation == 'maximum':

                result = str(np.max(numbers))

            elif operation == 'minimum':

                result = str(np.min(numbers))

    return render(request, 'numpy.html', {
        'columns': columns,
        'result': result,
        'selected_column': column
    })


# 5. MATPLOTLIB PAGE

def matplotlib_page(request):

    df = read_csv(request)

    if df is None:
        return redirect('home')

    x_columns = df.columns.tolist()

    y_columns = df.select_dtypes(
        include='number'
    ).columns.tolist()

    chart_image = None

    if request.method == 'POST':

        x = request.POST.get('x_column')

        y = request.POST.get('y_column')

        chart_type = request.POST.get('chart_type')

        if x in x_columns and y in y_columns:

            plt.figure()

            if chart_type == 'line':

                plt.plot(df[x], df[y], label=y)

            elif chart_type == 'bar':

                plt.bar(df[x], df[y], label=y)

            elif chart_type == 'pie':

                plt.pie(
                    df[y],
                    labels=df[x],
                    autopct='%1.1f%%'
                )

            plt.title(y + ' by ' + x)

            if chart_type != 'pie':

                plt.xlabel(x)

                plt.ylabel(y)

                plt.legend()

            buffer = io.BytesIO()

            plt.savefig(buffer, format='png')

            buffer.seek(0)

            chart_image = base64.b64encode(
                buffer.getvalue()
            ).decode('utf-8')

            buffer.close()

            plt.close()

    return render(request, 'matplotlib.html', {
        'x_columns': x_columns,
        'y_columns': y_columns,
        'chart_image': chart_image
    })