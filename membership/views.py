from django.shortcuts import render,redirect, HttpResponse
from django.http import JsonResponse
from database.models import Member,MemberForm
from django.urls import reverse
from .forms import SigninForm
from django.db.models import Q
from django.views.decorators.csrf import csrf_exempt
from django.template import loader

# Create your views here.

#check email
def check_email_exist(eml):
    row = Member.objects.filter(email=eml)
    if row.count()==0:
        return False
    else:
        return True
    
def member_signup(request):
    #check incoming email
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        email = request.GET.get('email','')
        exist = check_email_exist(email)
        return JsonResponse({'exist':exist})
    
    #if login already go to main page
    if 'id' in request.session:
        return redirect(reverse('member_home'))
    
    #if post data form form is incoming
    err_msg = None
    if request.method == 'POST':
        form = MemberForm(request.POST)

        if form.is_valid():
            #if email not exist save form into database
            if not check_email_exist(request.POST['email']):
                r = form.save()
                #after save immediately login to home menu 
                # and store some data in session
                request.session['id'] = r.id
                request.session['name'] = r.name
                return redirect(reverse('member_home'))
            
            else:
                err_msg = 'this user is existed'

        else:
            err_msg = 'data is not correct'

    else:
        form = MemberForm()

    action = reverse('member_signup')
    
    return render(request, 'signup.html', {
        'form':form,'action':action,'err_msg':err_msg
    })

@csrf_exempt
def index(request):
    if 'id' in request.session:
        return redirect(reverse('member_home'))
    
    #POST data in 
    err_msg = None
    if request.method == 'POST':
        form = SigninForm(request.POST)
        email = request.POST.get('email','')
        password = request.POST.get('password','')
        save = request.POST.get('save', False)

        #check email and password 
        row = Member.objects.filter(Q(email=email)&Q(password=password))

        #if have email in database
        if row.count() == 1:
            request.session['id'] = row[0].id
            request.session['name'] = row[0].name

            #create a HttpResponse object to send data 
            tmp = loader.get_template('member-home.html')
            data = {'name':row[0].name}
            response = HttpResponse(tmp.render(data, request))
            
            #if keep data in this PC is checked, keeo data in cookie
            if save:
                age = 86400 #1 day cookie
                response.set_cookie('email',value=email, max_age=age)
                response.set_cookie('password',value=password, max_age=age)
                response.set_cookie('save',value=save, max_age=age)
            
            else:
                response.delete_cookie('email')
                response.delete_cookie('password')
                response.delete_cookie('save')
            
            return response
        
        else:
            err_msg = 'email or password is incorrect'

    #if web page have cookie 
    #read cookie and fill form
    elif 'email' in request.COOKIES:
        email = request.COOKIES.get('email','')
        password = request.COOKIES.get('password','')
        save = request.COOKIES.get('save',False)
        form = SigninForm(
            initial={'email':email, 'password':password, 'save':save}
        )
    
    else:
        form = SigninForm()
    
    return render(request, 'index.html', {'form':form, 'err_msg':err_msg})

def member_home(request):

    if 'id' not in request.session:
        return redirect(reverse('member_signin'))
    
    id = request.session['id']
    name = request.session['name']

    return render(request, 'member-home.html',{'id':id,'name':name})

def member_signout(request):
    if 'id' in request.session:
        del request.session['id']
        del request.session['name']

    return redirect(reverse('member_signin'))

def member_resign(request):
    if 'id' in request.session:
        id = request.session['id']
        Member.objects.get(id = id).delete()
        del request.session['id']
        del request.session['name']

    return redirect(reverse('index'))

def member_update(request):
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        email = request.GET.get('email','')
        exist = check_email_exist(email)
        return JsonResponse({'exist':exist})
    
    if 'id' not in request.session:
        return redirect(reverse('member_signin'))
    
    id = request.session['id']

    if request.method =='POST':
        row = Member.objects.get(id = id)
        form = MemberForm(instance=row, data=request.POST)
        if form.is_valid():
            form.save()

            #update name in session
            request.session['name'] = row.name
        
        #return to home page
        return redirect(reverse('member_home'))
    
    else:
        row = Member.objects.get(id=id)
        form = MemberForm(instance=row)
        action = reverse('member_update')
        err_msg = None

    return render(request, 'signup.html', {'form':form, 'action':action, 'err_msg':err_msg}) 