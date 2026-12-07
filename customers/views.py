from django.http import JsonResponse


def customer_health(request):
    return JsonResponse({
        "status": "success",
        "application": "customers",
        "message": "Customer service is running"
    })
def customer_info(request):
    return JsonResponse({
        "Id":1,
        "Name":"Ashwani kumae",
        "message":"Custormer info is running properly"
    },status=202)