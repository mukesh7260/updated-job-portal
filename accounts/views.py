# registration/views.py
from rest_framework import status
from .serializers import *
from .models import *
from django.contrib.auth import authenticate, login
from rest_framework.decorators import api_view
from rest_framework import status
from rest_framework.views import APIView
from rest_framework import status
from .models import Job
from .serializers import JobSerializer
from django.shortcuts import get_object_or_404
from rest_framework.response import Response
from rest_framework import status
from .models import Blog
from .serializers import BlogSerializer
from django.contrib.auth.tokens import default_token_generator
import random
import string
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.template.loader import render_to_string
from django.core.cache import cache
from django.utils import timezone
from rest_framework.authtoken.models import Token
from rest_framework.exceptions import AuthenticationFailed
from django.conf import settings
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.exceptions import NotFound
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter
from django.db.models import Q 
from django.contrib.auth.hashers import make_password
from django.contrib.auth.hashers import check_password
from rest_framework.generics import CreateAPIView









class AdvancedsJobSearchAPIView(APIView):
    def get(self, request):
        job_type = request.query_params.get('jobType')
        job_role = request.query_params.get('jobRole')
        company_name = request.query_params.get('companyName')
        company_type = request.query_params.get('companyType')
        industry = request.query_params.get('industry')
        queryset = AdvancedJobSearch.objects.all()
        if job_type:
            queryset = queryset.filter(jobType__icontains=job_type)
        if job_role:
            queryset = queryset.filter(jobRole__icontains=job_role)
        if company_name:
            queryset = queryset.filter(companyName__icontains=company_name)
        if company_type:
            queryset = queryset.filter(companyType__icontains=company_type)
        if industry:
            queryset = queryset.filter(industry__icontains=industry)
        serializer = AdvancedJobSearchSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

class RegistrationView(APIView):
    def post(self, request):
        serializer = CustomUserSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()  # This will call the create method in the serializer
            return Response({'Message': 'User created successfully'}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get(self, request):
        users = CustomUser.objects.all()
        serializer = CustomUserSerializer(users, many=True)
        return Response(serializer.data)

# class LoginView(APIView):
#     def post(self, request):
#         email = request.data.get('email')
#         password = request.data.get('password')

#         # Authenticate the user using email as the identifier
#         user = authenticate(request, username=email, password=password)

#         if user is not None:
#             # User is authenticated successfully
#             return Response({
#                 'message': 'Login successful!',
#                 # 'email': user.email,
#                 # 'full_name': user.full_name,
#                 # Optionally, return a token or other data
#             }, status=status.HTTP_200_OK)
#         else:
#             # Authentication failed
#             return Response({'error': 'Invalid email or password.'}, status=status.HTTP_400_BAD_REQUEST)











from django.contrib.auth.hashers import check_password
from rest_framework.exceptions import AuthenticationFailed
from accounts.utils import get_tokens_for_user

class LoginView(APIView):
    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')

        if not email or not password:
            return Response(
                {'error': 'Email and password are required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            user = CustomUser.objects.get(email=email)

            if not check_password(password, user.password):
                raise AuthenticationFailed('Invalid credentials')

            tokens = get_tokens_for_user(user)

            return Response({
                'message': 'Login successful',
                'tokens': tokens,
                'email': user.email
            }, status=status.HTTP_200_OK)

        except CustomUser.DoesNotExist:
            raise AuthenticationFailed('Invalid credentials')




class LogoutAPIView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request, id=None):
        try:
            user = get_object_or_404(CustomUser, id=id)
            if user.email != request.data.get('email'):
                return Response({"error": "You are not authorized to logout this user"}, status=status.HTTP_403_FORBIDDEN)
            refresh_token = request.data.get("refresh_token")
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
                return Response({'message': 'Logout successful'}, status=status.HTTP_200_OK)
            else:
                return Response({"error": "Refresh token required"}, status=status.HTTP_400_BAD_REQUEST)   
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        
class EmployerSignUpView(APIView):
    def post(self, request):
        serializer = EmployerSignUpSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class EmployerLoginView(APIView):
    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')

        try:
            employer = Employer.objects.get(email=email)

            # Check if the provided password matches the stored password
            if employer.password == password:
                return Response({'message': 'Login successful'}, status=status.HTTP_200_OK)
            else:
                return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
        except Employer.DoesNotExist:
            return Response({'error': 'Employer not found'}, status=status.HTTP_404_NOT_FOUND)


from rest_framework import generics

class MyProfileListCreateView(generics.ListCreateAPIView):
    queryset = MyProfile.objects.all()
    serializer_class = MyProfileSerializer



class EmpMyprofleApiview(APIView):
    def post(self, request):
        serializer = EmpMyProfileSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def get(self, request, pk=None):
        if pk:
            try:
                profile = EmpMyProfile.objects.get(pk=pk) 
            except EmpMyProfile.DoesNotExist:
                return Response({'error': 'Profile not found'}, status=status.HTTP_404_NOT_FOUND)
            serializer = EmpMyProfileSerializer(profile)
            return Response(serializer.data, status=status.HTTP_200_OK)
        else:
            profiles = EmpMyProfile.objects.all()  
            serializer = EmpMyProfileSerializer(profiles, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)

    def put(self, request, pk=None):
        if pk is None:
            return Response({'error': 'Profile ID is required for update'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            profile = EmpMyProfile.objects.get(pk=pk)  
        except EmpMyProfile.DoesNotExist:
            return Response({'error': 'Profile not found'}, status=status.HTTP_404_NOT_FOUND)
        serializer = EmpMyProfileSerializer(profile, data=request.data, partial=False)  
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    # ✅ PATCH METHOD (Partial Update)
    def patch(self, request, pk=None):
        if pk is None:
            return Response(
                {'error': 'Profile ID is required for update'},
                status=status.HTTP_400_BAD_REQUEST
            )
        try:
            profile = EmpMyProfile.objects.get(pk=pk)
        except EmpMyProfile.DoesNotExist:
            return Response(
                {'error': 'Profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        serializer = EmpMyProfileSerializer(
            profile,
            data=request.data,
            partial=True   # 🔥 Key difference
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    



import random
import resend
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from datetime import timedelta
from .models import CustomUser

class EmpMyProfileSendOtpApiView(APIView):
    def post(self, request):
        email = request.data.get('email')

        if not email:
            return Response(
                {'error': 'Email is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        profiles = CustomUser.objects.filter(email=email)

        if not profiles.exists():
            return Response(
                {'error': 'Email not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        try:
            for profile in profiles:
                otp = random.randint(100000, 999999)

                # ✅ Save OTP
                profile.otp_register = otp
                profile.otp_created_at = timezone.now()  # recommended
                profile.save()

                # ✅ Send OTP using Resend
                resend.Emails.send({
                    "from": "noreply@hola9.com",   # must be verified domain
                    "to": profile.email,
                    "subject": "Your OTP for Profile Access",
                    "html": f"""
                        <h2>OTP Verification</h2>
                        <p>Your OTP for accessing your profile is:</p>
                        <h1>{otp}</h1>
                        <p>This OTP will expire in <b>15 minutes</b>.</p>
                        <br>
                        <p>If you didn’t request this, please ignore this email.</p>
                    """
                })

            return Response(
                {'message': 'OTP sent to the registered email.'},
                status=status.HTTP_200_OK
            )

        except Exception as e:
            print("Resend Error:", e)
            return Response(
                {'error': 'Failed to send OTP email'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )






class EmpMyprofleVerifyotpApiview(APIView):
    def post(self, request):
        email = request.data.get('email')
        otp = request.data.get('otp')
        

        if not email or not otp:
            return Response({'error': 'Email and OTP are required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            profile = CustomUser.objects.get(email=email)
                
            if profile.otp_register == otp:
                # Optionally, clear the OTP after successful verification
                profile.otp_register = None  # Clear OTP to prevent reuse
                profile.save()
                return Response({'message': 'OTP verified successfully.'}, status=status.HTTP_200_OK)
            else:
                return Response({'error': 'Invalid OTP'}, status=status.HTTP_400_BAD_REQUEST)

        except EmpMyProfile.DoesNotExist:
            return Response({'error': 'Email not found'}, status=status.HTTP_404_NOT_FOUND)

# class UpdateMyProfileView(generics.RetrieveUpdateDestroyAPIView):
#     queryset = MyProfile.objects.all()
#     serializer_class = MyProfileSerializer
from django.http import Http404

class UpdateMyProfileView(APIView):
    def get_object(self, pk):
        try:
            return MyProfile.objects.get(pk=pk)
        except MyProfile.DoesNotExist:
            raise Http404

    def get(self, request, pk, format=None):
        # Retrieve a single user profile
        profile = self.get_object(pk)
        serializer = MyProfileSerializer(profile)
        return Response(serializer.data)

    def put(self, request, pk, format=None):
        profile = self.get_object(pk)
        serializer = MyProfileSerializer(profile, data=request.data, partial=True)
        if serializer.is_valid():
        
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk, format=None):
        profile = self.get_object(pk)
        profile.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

class MyProfileUpdateView(APIView):
    def get_object(self, register_id):
        try:
            # Assuming register_id is the ID of the associated CustomUser
            return MyProfile.objects.get(email=CustomUser.objects.get(id=register_id).email)
        except MyProfile.DoesNotExist:
            return None

    def get(self, request, register_id):
        myprofile = self.get_object(register_id)
        if myprofile is not None:
            serializer = MyProfileSerializer(myprofile)
            return Response(serializer.data)
        else:
            return Response(status=status.HTTP_404_NOT_FOUND)

    def put(self, request, register_id):
        myprofile = self.get_object(register_id)
        if myprofile is not None:
            serializer = MyProfileSerializer(myprofile, data=request.data,partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response(status=status.HTTP_404_NOT_FOUND)
 

class CourseList(generics.ListCreateAPIView):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer

class ProfileHighlighterList(generics.ListCreateAPIView):
    queryset = ProfileHighlighter.objects.all()
    serializer_class = ProfileHighlighterSerializer

class BoostnowProfileFormList(generics.ListCreateAPIView):
    queryset = BoostnowProfileForm.objects.all()
    serializer_class = BoostnowProfileFormSerializer

class AdvancedJobSearchList(generics.ListCreateAPIView):
    queryset = AdvancedJobSearch.objects.all()
    serializer_class = AdvancedJobSearchSerializer

class CourseDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer

class ProfileHighlighterDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = ProfileHighlighter.objects.all()
    serializer_class = ProfileHighlighterSerializer

class BoostnowProfileFormDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = BoostnowProfileForm.objects.all()
    serializer_class = BoostnowProfileFormSerializer

class AdvancedJobSearchDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = AdvancedJobSearch.objects.all()
    serializer_class = AdvancedJobSearchSerializer
    # filter_backends = [DjangoFilterBackend, SearchFilter]
    
    # # Specify the fields you want to filter on
    # filterset_fields = ['companyType', 'companyName', 'jobRole', 'jobType', 'industry']

    # # Specify the fields you want to be searchable
    # search_fields = ['companyType', 'companyName', 'jobRole', 'jobType', 'industry']


from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Job
from .serializers import JobSerializer
import re

class JobListCreateAPIView(APIView):
    def get(self, request, id=None):
        if id is not None:
            # Fetch single job by ID
            try:
                job = Job.objects.get(id=id)
                serializer = JobSerializer(job)
                return Response(serializer.data)
            except Job.DoesNotExist:
                return Response({"error": "Job not found."}, status=status.HTTP_404_NOT_FOUND)

        # Fetch all jobs with optional advanced filtering
        queryset = Job.objects.all()

        # Get query parameters
        job_role = request.query_params.get('jobRole')
        job_type = request.query_params.get('jobType')
        location = request.query_params.get('location')
        industry = request.query_params.get('industry')
        work_mode = request.query_params.get('workModes') or request.query_params.get('workMode')
        education = request.query_params.get('educations') or request.query_params.get('education')
        company_name = request.query_params.get('companyName')
        min_exp = request.query_params.get('minExp')
        max_exp = request.query_params.get('maxExp')
        min_sal = request.query_params.get('minSalary')
        max_sal = request.query_params.get('maxSalary')

        # Helper function to extract first number from string like "2 years", "5-8 LPA"
        def extract_number(value):
            if not value:
                return None
            match = re.search(r'\d+', str(value))
            return int(match.group()) if match else None

        # Apply filters (case-insensitive partial match)
        if job_role:
            queryset = queryset.filter(jobRole__icontains=job_role)
        if job_type:
            queryset = queryset.filter(jobType__icontains=job_type)
        if location:
            queryset = queryset.filter(location__icontains=location)
        if industry:
            queryset = queryset.filter(industry__icontains=industry)
        if work_mode:
            queryset = queryset.filter(workMode__icontains=work_mode)
        if education:
            queryset = queryset.filter(educationRequirement__icontains=education)
        if company_name:
            queryset = queryset.filter(companyName__icontains=company_name)

        # For experience and salary: since stored as strings, we do Python-level filtering
        if min_exp or max_exp or min_sal or max_sal:
            filtered_jobs = []
            for job in queryset:
                job_min_exp = extract_number(job.minExp)
                job_max_exp = extract_number(job.maxExp)
                job_min_sal = extract_number(job.minSal)
                job_max_sal = extract_number(job.maxSal)

                min_exp_num = extract_number(min_exp) if min_exp else None
                max_exp_num = extract_number(max_exp) if max_exp else None
                min_sal_num = extract_number(min_sal) if min_sal else None
                max_sal_num = extract_number(max_sal) if max_sal else None

                # Experience checks
                exp_match = True
                if min_exp_num is not None and job_min_exp is not None:
                    if job_min_exp < min_exp_num:
                        exp_match = False
                if max_exp_num is not None and job_max_exp is not None:
                    if job_max_exp > max_exp_num:
                        exp_match = False

                # Salary checks
                sal_match = True
                if min_sal_num is not None and job_min_sal is not None:
                    if job_min_sal < min_sal_num:
                        sal_match = False
                if max_sal_num is not None and job_max_sal is not None:
                    if job_max_sal > max_sal_num:
                        sal_match = False

                if exp_match and sal_match:
                    filtered_jobs.append(job)

            queryset = filtered_jobs  # Replace queryset with filtered list

        # Serialize final results
        serializer = JobSerializer(queryset, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = JobSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def put(self, request, id):
        try:
            job = Job.objects.get(id=id)
        except Job.DoesNotExist:
            return Response({"error": "Job not found."}, status=status.HTTP_404_NOT_FOUND)

        serializer = JobSerializer(job, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, id):
        try:
            job = Job.objects.get(id=id)
            job.delete()
            return Response({"message": "Job deleted successfully."}, status=status.HTTP_204_NO_CONTENT)
        except Job.DoesNotExist:
            return Response({"error": "Job not found."}, status=status.HTTP_404_NOT_FOUND)



from django.contrib.auth import authenticate
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

class LoginAPIView(APIView):

    def post(self, request):
        # Get username and password from request data
        username = request.data.get('username')
        password = request.data.get('password')

        # Check if both fields are provided
        if not username or not password:
            return Response({"error": "Username and password are required."}, status=status.HTTP_400_BAD_REQUEST)

        # Authenticate user
        user = authenticate(username=username, password=password)

        # Check if authentication was successful
        if user is not None:
            # Return a success response (e.g., with token or user details)
            return Response({"message": "Login successful", "user_id": user.id, "username": user.username}, status=status.HTTP_200_OK)
        else:
            # Return error if authentication failed
            return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)
    def post(self, request):
        serializer = JobSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class JobDetailAPIView(APIView):
    def get_object(self, pk):
        return get_object_or_404(Job, pk=pk)

    def get(self, request, pk):
        job = self.get_object(pk)
        serializer = JobSerializer(job)
        return Response(serializer.data)

    def put(self, request, pk):
        job = self.get_object(pk)
        serializer = JobSerializer(job, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        job = self.get_object(pk)
        job.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)




class BlogListCreateAPIView(APIView):
    def get(self, request):
        blogs = Blog.objects.all()
        serializer = BlogSerializer(blogs, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = BlogSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class BlogDetailAPIView(APIView):
    def get_object(self, pk):
        return get_object_or_404(Blog, pk=pk)

    def get(self, request, pk):
        blog = self.get_object(pk)
        serializer = BlogSerializer(blog)
        return Response(serializer.data)

    def put(self, request, pk):
        blog = self.get_object(pk)
        serializer = BlogSerializer(blog, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        blog = self.get_object(pk)
        blog.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ContactDetailView(APIView):
    def get(self, request, id=None, format=None):
        if id is not None:
            try:
                contact = ContactDetails.objects.get(id=id)
                serializer = ContactDetailsSerializer(contact)
                return Response(serializer.data, status=status.HTTP_200_OK)
            except ContactDetails.DoesNotExist:
                return Response({'error': 'Contact not found'}, status=status.HTTP_404_NOT_FOUND)
        else:
            contacts = ContactDetails.objects.all()
            serializer = ContactDetailsSerializer(contacts, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)
   
    def post(self,request,format=None):
        serializer = ContactDetailsSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data,status=status.HTTP_201_CREATED)
        return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)


class ReviewOnJObsViews(APIView):
    def get(self, request, format=None):
        limit = request.query_params.get("limit")


        if limit is not None:
            reviews = ReviewOnJobs.objects.all().order_by('-id')[:int(limit)]
        else:
            reviews = ReviewOnJobs.objects.all()


        # Serialize the queryset using the serializer
        serializer = ReviewOnJobsSerializer(reviews, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


    def post(self,request,format=None):
       serializer = ReviewOnJobsSerializer (data=request.data)
       if serializer.is_valid():
           serializer.save()
           return Response(serializer.data,status=status.HTTP_201_CREATED)  
       return Response (serializer.errors,status=status.HTTP_400_BAD_REQUEST)



###################### reset password  for register user ######################        
class SendPasswordResetEmailView(APIView):
  def post(self, request, format=None):
    serializer = SendPasswordResetEmailSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    return Response({'msg':'Password Reset link send. Please check your Email'}, status=status.HTTP_200_OK)

# ####################################################### new code for reset password by mukesh ###################################


# class ForgotPasswordView(APIView):
#     def post(self, request):
#         email = request.data.get('email')
#         if not email:
#             return Response({'error': 'Email is required'}, status=status.HTTP_400_BAD_REQUEST)
#         try:
#             user = CustomUser.objects.get(email=email)
#         except CustomUser.DoesNotExist:
#             return Response({'error': 'User with this email does not exist'}, status=status.HTTP_404_NOT_FOUND)
#         token = default_token_generator.make_token(user)
#         uid = urlsafe_base64_encode(force_bytes(user.pk))
#         base_url = request.build_absolute_uri('/')  # Get the base URL
#         reset_url = f"{base_url}accounts/api/reset-password-confirm/{uid}/{token}/"
#         send_mail(
#             'Password Reset Request',
#             f'Click the link below to reset your password:\n{reset_url}',
#             'mk2648054@gmail.com',
#             [user.email],
#             fail_silently=False,
#         )
#         return Response({'message': 'Password reset email sent'}, status=status.HTTP_200_OK)
    
# class ForgotPasswordView(APIView):
#     def post(self, request):
#         email = request.data.get('email')
#         if not email:
#             return Response({'error': 'Email is required'}, status=status.HTTP_400_BAD_REQUEST)
#         try:
#             user = CustomUser.objects.get(email=email)
#         except CustomUser.DoesNotExist:
#             return Response({'error': 'User with this email does not exist'}, status=status.HTTP_404_NOT_FOUND)
#         token = default_token_generator.make_token(user)
#         uid = urlsafe_base64_encode(force_bytes(user.pk))
#         # base_url = 'https://jobadmin.hola9.com/accounts/'  # Set your desired base URL
#         base_url = 'https://jobportal-42193.web.app/PasswordChange/'
#         # reset_url = f"{base_url}api/reset-password-confirm/{uid}/{token}/"
#         # reset_url = f"{base_url}PasswordChange/{uid}/{token}/"
#         reset_url = f"{base_url}{uid}/{token}/"
#         send_mail(
#             'Password Reset Request',
#             f'Click the link below to reset your password:\n{reset_url}',
#             'mk2648054@gmail.com',
#             [user.email],
#             fail_silently=False,
#         )
#         return Response({'message': 'Password reset email sent'}, status=status.HTTP_200_OK)













# class ForgotPasswordView(APIView):
#     def generate_otp(self):
#         """Generate a 6-digit random OTP."""
#         return random.randint(100000, 999999)
    
#     def post(self, request):
#         serializer = CustomUserSerializer(data=request.data)
#         if serializer.is_valid():
#             email = serializer.validated_data['email']
#             try:
#                 # Get the CustomUser entry using the email
#                 user = CustomUser.objects.get(email=email)
                
#                 otp = self.generate_otp()
#                 # Store the OTP in cache for 15 minutes (900 seconds)
#                 cache.set(f"otp_{user.id}", otp, timeout=900) 
                
#                 email_message = f"Your OTP for resetting your password is: {otp}. It will expire in 15 minutes."                
#                 send_mail(
#                     'Password Reset OTP',
#                     email_message,
#                     'your_email@example.com',  # Replace with your email
#                     [user.email],
#                     fail_silently=False,
#                 )
#                 return Response({'message': 'OTP sent to your email.'}, status=status.HTTP_200_OK)
#             except CustomUser.DoesNotExist:
#                 return Response({'error': 'Email not found'}, status=status.HTTP_404_NOT_FOUND)

#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)











# class ForgotPasswordView(APIView):
#     def post(self, request):
#         serializer = ForgotPasswordSerializer(data=request.data)
#         if serializer.is_valid():
#             email = serializer.validated_data['email']
#             try:
#                 # Get the CustomUser entry using the email
#                 user = CustomUser.objects.get(email=email)
                
#                 # Generate the password reset link
#                 uid = urlsafe_base64_encode(force_bytes(user.pk))
#                 token = default_token_generator.make_token(user)
#                 reset_link = f"http://127.0.0.1:8000/accounts/confirm-password/{uid}/" # Local path
#                 # reset_link = f"https://jobportal-42193.web.app/PasswordChange/:id/:token"

#                 # Prepare the email message
#                 email_message = (
#                     f"You can reset your password using the following link:\n{reset_link}"
#                 )
                
#                 send_mail(
#                     'Password Reset Link',
#                     email_message,
#                     'mk2648054@gmail.com',  # Replace with your email
#                     [user.email],
#                     fail_silently=False,
#                 )
#                 return Response({'message': 'Password reset link sent to your email.'}, status=status.HTTP_200_OK)
#             except CustomUser.DoesNotExist:
#                 return Response({'error': 'Email not found'}, status=status.HTTP_404_NOT_FOUND)

#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)















import random
import resend
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import CustomUser, AccountUserOtp
from .serializers import ForgotPasswordSerializer
from django.utils import timezone
from datetime import timedelta

class ForgotPasswordView(APIView):
    def post(self, request):
        serializer = ForgotPasswordSerializer(data=request.data)

        if serializer.is_valid():
            email = serializer.validated_data['email']

            try:
                user = CustomUser.objects.get(email=email)

                # Generate 6-digit OTP
                otp = random.randint(100000, 999999)

                # Delete old OTPs (important)
                AccountUserOtp.objects.filter(email=user).delete()

                # Save OTP
                AccountUserOtp.objects.create(
                    email=user,
                    user_otp=otp,
                    created_at=timezone.now()
                )

                # Send OTP via Resend
                resend.Emails.send({
                    "from": "noreply@hola9.com",
                    "to": user.email,
                    "subject": "Password Reset OTP",
                    "html": f"""
                        <h2>Password Reset OTP</h2>
                        <p>Hello {user.full_name or 'User'},</p>
                        <p>Your OTP for password reset is:</p>
                        <h1>{otp}</h1>
                        <p>This OTP is valid for 5 minutes.</p>
                        <p>If you didn't request this, please ignore this email.</p>
                    """
                })

                return Response(
                    {'message': 'OTP generated and sent to your email.'},
                    status=status.HTTP_200_OK
                )

            except CustomUser.DoesNotExist:
                return Response(
                    {'error': 'Email not found'},
                    status=status.HTTP_404_NOT_FOUND
                )

            except Exception as e:
                print("Resend Error:", e)
                return Response(
                    {'error': 'Failed to send OTP'},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)








    
# class PasswordResetConfirmView(APIView):
#     def post(self, request, uidb64, token):
#         try:
#             uid = urlsafe_base64_decode(uidb64).decode()
#             user = CustomUser.objects.get(pk=uid)
#         except (TypeError, ValueError, OverflowError, CustomUser.DoesNotExist):
#             user = None
#         if user is not None and default_token_generator.check_token(user, token):
#             new_password = request.data.get('new_password')
#             confirm_new_password = request.data.get('confirm_new_password')
#             if not new_password or not confirm_new_password:
#                 return Response({'error': 'Both new password and confirm password are required'}, status=status.HTTP_400_BAD_REQUEST)
#             if new_password != confirm_new_password:
#                 return Response({'error': 'New password and confirm password do not match'}, status=status.HTTP_400_BAD_REQUEST)
#             user.set_password(new_password)
#             user.save()
#             return Response({'message': 'Password has been reset successfully'}, status=status.HTTP_200_OK)
#         else:
#             return Response({'error': 'Invalid token'}, status=status.HTTP_400_BAD_REQUEST)









# class PasswordResetConfirmView(APIView):
#     def post(self, request, uidb64):
#         serializer = CustomforgetPasswordSerializer(data=request.data)
#         if serializer.is_valid():
#             try:
#                 uid = urlsafe_base64_decode(uidb64).decode()
#                 user = CustomUser.objects.get(id=uid)  
                
#                 new_password = serializer.validated_data['new_password']
#                 confirm_password = serializer.validated_data['confirm_new_password']
                
#                 # Check if new password and confirm password match
#                 if new_password != confirm_password:
#                     return Response({'error': 'New password and confirm password do not match.'}, status=status.HTTP_400_BAD_REQUEST)
                
#                 # Set the new password
#                 user.set_password(new_password)  # Use set_password to hash the password
#                 user.save()

#                 return Response({'message': 'Password reset successful.'}, status=status.HTTP_200_OK)
#             except CustomUser.DoesNotExist:
#                 return Response({'error': 'Invalid user.'}, status=status.HTTP_400_BAD_REQUEST)
        
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)













from django.contrib.auth.hashers import make_password
from rest_framework.exceptions import AuthenticationFailed

class PasswordResetConfirmView(APIView):
    def post(self, request):
        otp = request.data.get('otp')
        new_password = request.data.get('new_password')
        confirm_password = request.data.get('confirm_new_password')

        if not otp or not new_password or not confirm_password:
            return Response(
                {'error': 'All fields are required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if new_password != confirm_password:
            return Response(
                {'error': 'New password and confirm password do not match'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            # ✅ Validate OTP
            account_user_otp = AccountUserOtp.objects.get(user_otp=otp)

            # ✅ Get user
            user = CustomUser.objects.get(email=account_user_otp.email)

            # ✅ HASH PASSWORD (CRITICAL FIX)
            user.set_password(new_password)
            user.save()

            # ✅ Invalidate OTP after use
            account_user_otp.delete()

            return Response(
                {'message': 'Password reset successful. You can now login.'},
                status=status.HTTP_200_OK
            )

        except AccountUserOtp.DoesNotExist:
            raise AuthenticationFailed('Invalid or expired OTP')

        except CustomUser.DoesNotExist:
            raise AuthenticationFailed('User not found')




















class UserPasswordResetView(APIView):
 
  def post(self, request, uid, token, format=None):
    serializer = UserPasswordResetSerializer(data=request.data, context={'uid':uid, 'token':token})
    serializer.is_valid(raise_exception=True)
    return Response({'msg':'Password Reset Successfully'}, status=status.HTTP_200_OK)  

class SendPasswordResetEmailEmployeerView(APIView):
  def post(self, request, format=None):
    serializer = SendPasswordResetEmailEmployeerSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    return Response({'msg':'Password Reset link send. Please check your Email'}, status=status.HTTP_200_OK)


class UserPasswordResetEmployeerView(APIView):
 
  def post(self, request, uid, token, format=None):
    serializer = UserPasswordResetEmployeerSerializer(data=request.data, context={'uid':uid, 'token':token})
    serializer.is_valid(raise_exception=True)
    return Response({'msg':'Password Reset Successfully'}, status=status.HTTP_200_OK)   

class EmployerProfileUpdateView(APIView):
    def get_object(self, employer_id):
        try:
            # Assuming register_id is the ID of the associated CustomUser
            # employer_user=Employer.objects.get(id=employer_id).email
            return MyProfile.objects.get(email=Employer.objects.get(id=employer_id).email)
           
        except MyProfile.DoesNotExist:
            return None
       
    def get(self, request, employer_id):
        myprofile = self.get_object(employer_id)
        if myprofile is not None:
            serializer = MyProfileSerializer(myprofile)
            return Response(serializer.data)
        else:
            return Response(status=status.HTTP_404_NOT_FOUND)


    def put(self, request, employer_id):
        myprofile = self.get_object(employer_id)
        if myprofile is not None:
            serializer = MyProfileSerializer(myprofile, data=request.data,partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response(status=status.HTTP_404_NOT_FOUND)       
        
        
class ReviewListCreateAPIView(APIView):
    def get(self, request):
        reviews = Review.objects.all()
        serializer = ReviewSerializer(reviews, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = ReviewSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ReviewRetrieveUpdateDestroyAPIView(APIView):
    def get_object(self, pk):
        try:
            return Review.objects.get(pk=pk)
        except Review.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)

    def get(self, request, pk):
        review = self.get_object(pk)
        serializer = ReviewSerializer(review)
        return Response(serializer.data)

    def put(self, request, pk):
        review = self.get_object(pk)
        serializer = ReviewSerializer(review, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        review = self.get_object(pk)
        review.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
    
class BookDemoListCreateAPIView(generics.ListCreateAPIView):
    queryset = BookDemo.objects.all()
    serializer_class = BookDemoSerializer

# class BookDemoRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
#     queryset = BookDemo.objects.all()
#     serializer_class = BookDemoSerializer

class BookDemoRetrieveUpdateDestroyAPIView(APIView):
    def get_object(self, pk):
        try:
            return BookDemo.objects.get(pk=pk)
        except Review.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)

    def get(self, request, pk):
        review = self.get_object(pk)
        serializer = BookDemoSerializer(review)
        return Response(serializer.data)

    def put(self, request, pk):
        review = self.get_object(pk)
        serializer = BookDemoSerializer(review, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        review = self.get_object(pk)
        review.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


# ******************************************************************************************* 
# from django.contrib.auth.models import User
from django.core.mail import send_mail
from .models import CustomUser
import secrets
import string




import random
import string
import resend
from django.db import transaction

from django.conf import settings
from django.contrib.auth.hashers import make_password
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import EmployerRegistration, RandomPass
from .serializers import EmployerRegistrationSerializer

# Initialize Resend
resend.api_key = settings.RESEND_API_KEY


class EmployerRegistrationAPIView(APIView):

    def get(self, request, id=None):
        if id:
            try:
                employer = EmployerRegistration.objects.get(id=id)
                serializer = EmployerRegistrationSerializer(employer)
                return Response(serializer.data)
            except EmployerRegistration.DoesNotExist:
                return Response(
                    {'error': 'Employer not found'},
                    status=status.HTTP_404_NOT_FOUND
                )

        employers = EmployerRegistration.objects.all()
        serializer = EmployerRegistrationSerializer(employers, many=True)
        return Response(serializer.data)

class EmployerRegistrationAPIView(APIView):

    @staticmethod
    def generate_random_password(length=12):
        chars = string.ascii_letters + string.digits
        return ''.join(random.choice(chars) for _ in range(length))

    def post(self, request):
        password = self.generate_random_password()

        serializer = EmployerRegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            with transaction.atomic():

                # ✅ Save employer profile
                employer = serializer.save()

                # ✅ Save HASHED password in RandomPass
                RandomPass.objects.create(
                    email=employer.email,
                    passwordname=make_password(password)  # 🔐 HASHED
                )

                # ✅ Send credentials
                resend.Emails.send({
                    "from": "noreply@hola9.com",
                    "to": employer.email,
                    "subject": "Your Employer Login Credentials",
                    "html": f"""
                        <h2>Welcome to Hola9 Jobs</h2>
                        <p>Email: {employer.email}</p>
                        <p>Password: {password}</p>
                        <p>Please change your password after login.</p>
                    """
                })

        except Exception as e:
            print("Registration Error:", e)
            return Response(
                {'error': 'Registration failed. Email not sent.'},
                status=500
            )

        return Response(
            {'message': 'Employer registered successfully'},
            status=201
        )


    def put(self, request, id=None):
        try:
            employer = EmployerRegistration.objects.get(id=id)
        except EmployerRegistration.DoesNotExist:
            return Response(
                {'error': 'Employer not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = EmployerRegistrationSerializer(employer, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(serializer.data, status=status.HTTP_200_OK)

      
class EmployerRegisteredProfileAPIView(APIView):
    def get(self, request, id=None):
        if id:
            employer = get_object_or_404(EmployerRegistration, id=id)
            otp = random.randint(100000, 999999)
            employer.otp = otp
            employer.save()
            subject = 'otp for employee register profile'
            message = f'Hello {employer.email},\n\nYour OTP code is: {otp}\n\nPlease use this code to proceed.'
            from_email = 'mk2648054@gmail.com'
            recipient_list = [employer.email] 
            try:
                send_mail(subject, message, from_email, recipient_list)
            except Exception as e:
                return Response({"error": f"Failed to send email: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            return Response({"message": f"OTP sent to {employer.email}"}, status=status.HTTP_200_OK)
        else:
            employers = EmployerRegistration.objects.all()
            serializer = EmployerRegistrationSerializer(employers, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)
    def put(self, request, id=None):
        if id is None:
            return Response({"error": "ID is required for updating an employer."}, status=status.HTTP_400_BAD_REQUEST)
        employer = get_object_or_404(EmployerRegistration, id=id)
        otp_from_request = request.data.get('otp')
        if not otp_from_request:
            return Response({"error": "OTP is required to update the employer."}, status=status.HTTP_400_BAD_REQUEST)
        if otp_from_request != employer.otp:
            return Response({"error": "Invalid OTP."}, status=status.HTTP_400_BAD_REQUEST)
        serializer = EmployerRegistrationSerializer(employer, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)




from django.contrib.auth.hashers import check_password
from rest_framework.exceptions import AuthenticationFailed

class LoginEmialAPIView(APIView):
    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')

        if not email or not password:
            return Response(
                {'error': 'Email and password are required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # ✅ Check employer exists
        employer = EmployerRegistration.objects.filter(email=email).last()
        if not employer:
            raise AuthenticationFailed('Invalid credentials')

        # ✅ Get password record
        random_pass = RandomPass.objects.filter(email=email).last()
        if not random_pass:
            raise AuthenticationFailed('Invalid credentials')

        # ✅ Verify hashed password
        if not check_password(password, random_pass.passwordname):
            raise AuthenticationFailed('Invalid credentials')

        # ✅ SUCCESS
        return Response(
            {
                'message': 'Login successful',
                'email': employer.email,
                'company_name': employer.company_name
            },
            status=status.HTTP_200_OK
        )



from django.contrib.auth.tokens import default_token_generator 

# Send otp for forgot password for employer
import random
import resend
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import EmployerRegistration, RandomPass
from .serializers import ResetPasswordRequestSerializer

# Initialize Resend
resend.api_key = settings.RESEND_API_KEY


class RstPwdEmployerAPIView(APIView):

    def generate_otp(self):
        return random.randint(100000, 999999)

    def post(self, request):
        serializer = ResetPasswordRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data['email']

        # ✅ Check employer exists
        employer = EmployerRegistration.objects.filter(email=email).first()
        if not employer:
            return Response(
                {'error': 'Email not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        otp = self.generate_otp()

        # ✅ Save OTP
        RandomPass.objects.create(
            email=email,
            otp=otp
        )

        try:
            # ✅ Send OTP via Resend
            resend.Emails.send({
                "from": "noreply@hola9.com",
                "to": email,
                "subject": "Employer Password Reset OTP",
                "html": f"""
                    <h2>Password Reset OTP</h2>
                    <p>Your OTP for resetting your password is:</p>
                    <h1>{otp}</h1>
                    <p>This OTP will expire in <strong>15 minutes</strong>.</p>
                    <br />
                    <p>If you did not request this, please ignore this email.</p>
                """
            })

            return Response(
                {'message': 'OTP sent to your email.'},
                status=status.HTTP_200_OK
            )

        except Exception as e:
            print("Resend Error:", e)
            return Response(
                {'error': 'Failed to send OTP'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class EmployerRegisteredProfileAPIView(APIView):
    def get(self, request, id=None):
        if id:
            employer = get_object_or_404(EmployerRegistrationProfile, id=id)
            serializer = EmployerRegistrationSerializerProfile(employer)
            return Response(serializer.data, status=status.HTTP_200_OK)
        else:
            employers = EmployerRegistrationProfile.objects.all()
            serializer = EmployerRegistrationSerializerProfile(employers, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)
        
    
    def post(self, request):
        serializer = EmployerRegistrationSerializerProfile(data=request.data)
        if serializer.is_valid():
            serializer.save()  
            return Response({'message': 'Employer registration successfully'} ,status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


    
    def put(self, request, id):
        employer = get_object_or_404(EmployerRegistrationProfile, id=id)  
        serializer = EmployerRegistrationSerializerProfile(employer, data=request.data)  
        
        if serializer.is_valid():
            serializer.save()  
            return Response({'message': 'Employer profile updated successfully'}, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def patch(self, request, id):
        employer = get_object_or_404(EmployerRegistrationProfile, id=id)
        serializer = EmployerRegistrationSerializerProfile(
            employer,
            data=request.data,
            partial=True   # 🔥 Important
        )
        if serializer.is_valid():
            serializer.save()
            return Response(
                {
                    'message': 'Employer profile partially updated successfully',
                    'data': serializer.data
                },
                status=status.HTTP_200_OK
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    

from django.contrib.auth.hashers import make_password
from rest_framework.exceptions import AuthenticationFailed

class OTPPasswordResetAPIView(APIView):
    def post(self, request):
        input_otp = request.data.get('otp')
        email = request.data.get('email')
        new_password = request.data.get('new_password')
        confirm_password = request.data.get('confirm_new_password')

        if not input_otp or not email or not new_password or not confirm_password:
            return Response(
                {'error': 'All fields are required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # ✅ Check employer exists
        if not EmployerRegistration.objects.filter(email=email).exists():
            raise AuthenticationFailed('Invalid email')

        # ✅ Validate OTP
        random_pass_entry = RandomPass.objects.filter(
            email=email,
            otp=input_otp
        ).last()

        if not random_pass_entry:
            return Response(
                {'error': 'OTP has expired or is invalid'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # ✅ Match passwords
        if new_password != confirm_password:
            return Response(
                {'error': 'New password and confirm password do not match'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # ✅ HASH PASSWORD (CRITICAL FIX)
        random_pass_entry.passwordname = make_password(new_password)

        # ✅ Invalidate OTP after success
        random_pass_entry.otp = None
        random_pass_entry.save()

        return Response(
            {'message': 'Password reset successful'},
            status=status.HTTP_200_OK
        )




import random
import resend
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from .models import EmployerRegistration

class EmployerSendOTPAPIView(APIView):
    def post(self, request):
        email = request.data.get('email')

        if not email:
            return Response(
                {'error': 'Email is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            employer = EmployerRegistration.objects.get(email=email)

            # ✅ Generate OTP
            otp = random.randint(100000, 999999)

            # ✅ Save OTP (and time for expiry check later)
            employer.otp = otp
            employer.otp_created_at = timezone.now()
            employer.save()

            # ✅ Send OTP using Resend
            resend.Emails.send({
                "from": "noreply@hola9.com",   # must be verified domain
                "to": email,
                "subject": "OTP for Profile Edit",
                "html": f"""
                    <h2>OTP Verification</h2>
                    <p>Your OTP for editing your profile is:</p>
                    <h1>{otp}</h1>
                    <p>This OTP is valid for <b>15 minutes</b>.</p>
                    <br>
                    <p>If you did not request this, please ignore this email.</p>
                """
            })

            return Response(
                {'message': 'OTP sent to your email.'},
                status=status.HTTP_200_OK
            )

        except EmployerRegistration.DoesNotExist:
            return Response(
                {'error': 'Email not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        except Exception as e:
            print("Resend Error:", e)
            return Response(
                {'error': 'Failed to send OTP email'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        




from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from datetime import timedelta
from .models import EmployerRegistration

class EmployerVerifyOTPAPIView(APIView):
    def post(self, request):
        email = request.data.get('email')
        otp = request.data.get('otp')

        if not email or not otp:
            return Response(
                {'error': 'Email and OTP are required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            employer = EmployerRegistration.objects.get(email=email)

            # ❌ OTP not generated
            if not employer.otp or not employer.otp_created_at:
                return Response(
                    {'error': 'OTP not found or already used'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # ❌ OTP expired (15 minutes)
            if timezone.now() - employer.otp_created_at > timedelta(minutes=15):
                employer.otp = None
                employer.otp_created_at = None
                employer.save()
                return Response(
                    {'error': 'OTP expired'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # ❌ OTP mismatch (cast to string for safety)
            if str(employer.otp) != str(otp):
                return Response(
                    {'error': 'Invalid OTP'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # ✅ OTP verified successfully
            employer.otp = None
            employer.otp_created_at = None
            employer.save()

            return Response(
                {'message': 'OTP verified successfully.'},
                status=status.HTTP_200_OK
            )

        except EmployerRegistration.DoesNotExist:
            return Response(
                {'error': 'Email not found'},
                status=status.HTTP_404_NOT_FOUND
            )


from django.contrib.auth.hashers import check_password, make_password
from rest_framework.exceptions import AuthenticationFailed

class ChangePasswordView(APIView):
    def post(self, request):
        email = request.data.get('email')
        current_password = request.data.get('current_password')
        new_password = request.data.get('new_password')
        confirm_password = request.data.get('confirm_password')

        if not email or not current_password or not new_password or not confirm_password:
            return Response(
                {'error': 'All fields are required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # ✅ Check employer exists
        emp = EmployerRegistration.objects.filter(email=email).last()
        if not emp:
            raise AuthenticationFailed('Invalid credentials')

        # ✅ Get password record
        random_pass_entry = RandomPass.objects.filter(email=email).last()
        if not random_pass_entry:
            raise AuthenticationFailed('Invalid credentials')

        # ✅ Verify current password
        if not check_password(current_password, random_pass_entry.passwordname):
            return Response(
                {'error': 'Current password is incorrect'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        # ✅ Confirm new password
        if new_password != confirm_password:
            return Response(
                {'error': 'New password and confirm password do not match'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # ✅ SAVE HASHED PASSWORD (CRITICAL FIX)
        random_pass_entry.passwordname = make_password(new_password)
        random_pass_entry.save()

        return Response(
            {'message': 'Password updated successfully'},
            status=status.HTTP_200_OK
        )


        
# ************************************************************************************************ 
import random
import math

def generateOTP():
    digits = "0123456789"
    OTP = ""
    for i in range(4):
        OTP += digits[math.floor(random.random() * 10)]

    return OTP

def generatingOTP(number):
    OTP = generateOTP()

    return OTP


  
url = "https://www.fast2sms.com/dev/bulkV2"
@api_view(['GET', 'POST'])
def otpGeneration(request):
    number = request.data['number']
    print(number)
    generatedOTP = generatingOTP(number)
    print(generatedOTP)
    s=OTPVerifiaction.objects.filter(phone_number=number).delete()
    print("end")
    # querystring = {"authorization":"NYUAGPHmCO27kq39ir8WB6txeTuFXhEIsSdcoMp0gfyvJ1aDwLQbBluGHPZeV0iOCjLwfxvsYyoWgTaM","variables_values":generatedOTP,"route":"otp","numbers":number}
    querystring = {"authorization":"j7VCDKwiSolWJM8Q6YqLUhgnApZaxcOBNIPt9k1yRmGF2bzu5d4YCF25mlIc3gJ0hVe9BiMrp16KPvS8","variables_values":generatedOTP,"route":"otp","numbers":number}

    headers = {
    'cache-control': "no-cache"
    }
    response = requests.request("GET", url, headers=headers, params=querystring)
    print("start")
    print(response.text)
    if generatedOTP:
        data = OTPVerifiaction(phone_number=number, otp=generatedOTP)
        data.save()
        print(generatedOTP)
        return Response({"OTPSent": True})
    else:
        return Response({"OTPSent": False})


@api_view(['PUT'])
def checkOTP(request):
    number = request.data['number']
    otp = request.data['otp']
    print("checking time",number,otp)
    generatedOTP = OTPVerifiaction.objects.filter(
        phone_number=number).values_list('otp')
    print(generatedOTP)
    if generatedOTP[0][0] == otp:
        data = OTPVerifiaction.objects.get(phone_number=number)
        data.is_verfied = True
        data.save()
        return Response({"status": True})
    else:
        return Response({"status": False})
    
    


# **************************************************************************
# views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import OTP
from django.conf import settings
import random
import resend

# Set Resend API key
resend.api_key = settings.RESEND_API_KEY


class SendOTP(APIView):
    def post(self, request):
        email = request.data.get('email')

        if not email:
            return Response(
                {'error': 'Email is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Generate 6-digit OTP
        otp_code = ''.join(random.choices('0123456789', k=6))

        # Save OTP to database
        OTP.objects.create(email=email, otp_code=otp_code)

        try:
            # Send OTP via Resend
            resend.Emails.send({
                "from": "noreply@hola9.com",  # or noreply@hola9.com
                "to": email,
                "subject": "Your OTP Verification Code",
                "html": f"""
                    <h2>OTP Verification</h2>
                    <p>Your OTP is:</p>
                    <h1>{otp_code}</h1>
                    <p>This OTP is valid for 5 minutes.</p>
                """
            })

            return Response(
                {'message': 'OTP sent successfully'},
                status=status.HTTP_200_OK
            )

        except Exception as e:
            print("Resend Error:", e)
            return Response(
                {'error': 'Failed to send OTP'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class VerifyOTP(APIView):
    def post(self, request):
        email = request.data.get('email')
        otp_code = request.data.get('otp_code')

        if not email or not otp_code:
            return Response({'error': 'Email and OTP code are required'}, status=status.HTTP_400_BAD_REQUEST)

        # Check if OTP exists
        try:
            otp_instance = OTP.objects.get(email=email, otp_code=otp_code)
        except OTP.DoesNotExist:
            return Response({'error': 'Invalid OTP'}, status=status.HTTP_400_BAD_REQUEST)

        # If OTP is valid, delete it from the database
        # otp_instance.delete()
        otp_instance.is_verified = True
        otp_instance.save()

        return Response({'message': 'OTP verified successfully'}, status=status.HTTP_200_OK)




class JobApplyView(APIView):
    def get(self, request, id=None):
        if id is not None:
            try:
                job = Job.objects.get(id=id)
                jobserializer = JobSerializer(job)
                myempprofile = EmpMyProfile.objects.get(id=id)
                proserializer = EmpMyProfileSerializer(myempprofile)
                combined_data = {
                    'job': jobserializer.data,
                    'Myprofile': proserializer.data
                }
                return Response(combined_data, status=status.HTTP_200_OK)
            except Job.DoesNotExist:
                raise NotFound({'detail': 'Job not found.'})
            except MyProfile.DoesNotExist:
                raise NotFound({'detail': 'Profile not found.'})
       


class JobEmployProfiledashobard(APIView):
    def post(self, request):
        serializer = JobEmployeeProfileSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get(self, request, id=None):
        if id is not None:
            try:
                application = JobEmployeeProfile.objects.get(id=id)
                serializer = JobEmployeeProfileSerializer(application)
                return Response(serializer.data, status=status.HTTP_200_OK)
            except JobEmployeeProfile.DoesNotExist:
                raise NotFound({'detail': 'Job application not found.'})

        # Fetch all applications if no ID is provided
        applications = JobEmployeeProfile.objects.all()
        serializer = JobEmployeeProfileSerializer(applications, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def put(self, request, id):
        try:
            application = JobEmployeeProfile.objects.get(id=id)
        except JobEmployeeProfile.DoesNotExist:
            raise NotFound({'detail': 'Job application not found.'})

        serializer = JobEmployeeProfileSerializer(application, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, id):
        try:
            application = JobEmployeeProfile.objects.get(id=id)
        except JobEmployeeProfile.DoesNotExist:
            raise NotFound({'detail': 'Job application not found.'})

        serializer = JobEmployeeProfileSerializer(application, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, id):
        try:
            application = JobEmployeeProfile.objects.get(id=id)
        except JobEmployeeProfile.DoesNotExist:
            raise NotFound({'detail': 'Job application not found.'})

        application.delete()
        return Response({'detail': 'Job application deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)
    






class ChatView(APIView):
    def post(self, request):
        email = request.data.get('email')  
        write_message = request.data.get('write_message')  
        if not email or not write_message:
            return Response({'error': 'Email and message content are required.'}, status=status.HTTP_400_BAD_REQUEST)
        serializer = MessageSerializer(data=request.data)
        if serializer.is_valid():
            try:
                sender = CustomUser.objects.get(email=email) 
            except CustomUser.DoesNotExist:
                return Response({'error': 'User with this email does not exist.'}, status=status.HTTP_404_NOT_FOUND)
            message = serializer.save(sender_user=sender)  
            users = CustomUser.objects.all()
            for user in users:
                full_message = f"New Message from {sender.full_name}:\n\n{message.write_message}\n\nLink: {message.link or 'No link provided'}"
                send_mail(
                    subject=f'New Message from {sender.email , sender.full_name}',
                    message=full_message,
                    from_email='mk2648054@gmail.com',  
                    recipient_list=[user.email],
                    fail_silently=False,
                )
            return Response({'message': 'Message sent successfully!'}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get(self, request):
        messages = ChatMessage.objects.all()
        serializer = MessageSerializer(messages, many=True)
        return Response(serializer.data)




class JobRoleMatchAPIView(APIView):
    def get(self, request, id):
        try:
            user_profile = EmpMyProfile.objects.get(id=id)
        except EmpMyProfile.DoesNotExist:
            return Response({'error': 'User profile not found.'}, status=status.HTTP_404_NOT_FOUND)
        matched_jobs = Job.objects.filter(jobRole=user_profile.job_role_dashboard)

        if matched_jobs.exists():
            return Response({
                'message': 'Your job role is matched.',
                'matched_jobs': [
                    { 
                        'jobRole': job.jobRole 
                    } for job in matched_jobs
                ]
            }, status=status.HTTP_200_OK)
        else:
            return Response({'message': 'No matching job roles found.'}, status=status.HTTP_200_OK)







class CompanyReviewAPIView(APIView):
    def get(self, request, id=None):
        if id is not None:
            try:
                review = CompanyReview.objects.get(id=id)
                serializer = CompanyReviewSerializer(review)
                return Response(serializer.data, status=status.HTTP_200_OK)
            except CompanyReview.DoesNotExist:
                return Response({'error': 'Review not found.'}, status=status.HTTP_404_NOT_FOUND)

        reviews = CompanyReview.objects.all()
        serializer = CompanyReviewSerializer(reviews, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = CompanyReviewSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def put(self, request, id):
        try:
            review = CompanyReview.objects.get(id=id)
        except CompanyReview.DoesNotExist:
            return Response({'error': 'Review not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = CompanyReviewSerializer(review, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


from django.db.models import Avg

class RatingAPIView(APIView):
    def post(self, request):
        company_name = request.data.get('companyName')
        job_id = request.data.get('jobId')  # Get jobId from request
        rating = request.data.get('rating')

        # Check if required fields are present
        if not company_name or not job_id:
            return Response(
                {"error": "Both 'companyName' and 'jobId' are required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            # Fetch job by ID (unique) and validate company name matches
            job = Job.objects.get(id=job_id, companyName=company_name)
        except Job.DoesNotExist:
            return Response(
                {"error": "Job not found or company name does not match the job ID."},
                status=status.HTTP_404_NOT_FOUND
            )

        # Validate rating range
        if not (1 <= int(rating) <= 5):
            return Response(
                {"error": "Rating must be between 1 and 5."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Create the rating
        Rating.objects.create(company=job, rating=rating)
        return Response(
            {"message": "Rating submitted successfully."},
            status=status.HTTP_201_CREATED
        )

    # Keep the GET method unchanged
    def get(self, request):
            company_ratings = Rating.objects.values('company__id', 'company__companyName').annotate(avg_rating=Avg('rating'))
            response_data = [
                {
                    'id': company['company__id'],
                    'companyName': company['company__companyName'],
                    'averageRating': round(company['avg_rating'], 2) if company['avg_rating'] is not None else 0
                }
                for company in company_ratings
            ]
            return Response(response_data, status=status.HTTP_200_OK)
    
class FeedbackAPIView(APIView):
    def get(self, request, id=None):
        if id is not None:
            try:
                feedback = Feedback.objects.get(id=id)
                serializer = FeedbackSerializer(feedback)
                return Response(serializer.data, status=status.HTTP_200_OK)
            except Feedback.DoesNotExist:
                return Response({'error': 'Feedback not found'}, status=status.HTTP_404_NOT_FOUND)
        else:
            feedbacks = Feedback.objects.all().order_by('-created_at')
            serializer = FeedbackSerializer(feedbacks, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)
    
    def post(self, request):
        serializer = FeedbackSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'message': 'Your feedback has been submitted successfully!',
                'data': serializer.data
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def delete(self, request, id):
        try:
            feedback = Feedback.objects.get(id=id)
            feedback.delete()
            return Response({'message': 'Feedback deleted successfully'}, status=status.HTTP_204_NO_CONTENT)
        except Feedback.DoesNotExist:
            return Response({'error': 'Feedback not found'}, status=status.HTTP_404_NOT_FOUND)    


class WhatsAppSupportCreateView(CreateAPIView):
    queryset = WhatsAppSupport.objects.all()
    serializer_class = WhatsAppSupportSerializer
    
class ComplaintAPIView(APIView): 
    # GET: Get list of all or one specific 
    def get(self, request, id=None): 
        if id: 
            try: 
                complaint = Complaint.objects.get(id=id) 
                serializer = ComplaintSerializer(complaint) 
                return Response(serializer.data, status=status.HTTP_200_OK) 
            except Complaint.DoesNotExist: 
                return Response( 
                    {'error': 'Complaint not found'}, 
                    status=status.HTTP_404_NOT_FOUND) 
        else: 
            complaints = Complaint.objects.all().order_by('-created_at') 
            serializer = ComplaintSerializer(complaints, many=True) 
            return Response(serializer.data, status=status.HTTP_200_OK) 

    # POST: Create new complaint 
    def post(self, request): 
        serializer = ComplaintSerializer(data=request.data) 
        if serializer.is_valid(): 
            serializer.save() 
            return Response(serializer.data, status=status.HTTP_201_CREATED) 
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST) 
    
    # PUT: Update complaint 
    def put(self, request, id): 
        try: 
            complaint = Complaint.objects.get(id=id) 
        except Complaint.DoesNotExist: 
            return Response( 
                {'error': 'Complaint not found'}, 
                status=status.HTTP_404_NOT_FOUND 
            ) 

        serializer = ComplaintSerializer(complaint, data=request.data, partial=True) 
        if serializer.is_valid(): 
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK) 
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST) 

    # DELETE: Delete complaint 
    def delete(self, request, id): 
        try:
            complaint = Complaint.objects.get(id=id) 
            complaint.delete() 
            return Response(status=status.HTTP_204_NO_CONTENT) 
        except Complaint.DoesNotExist: 
            return Response( 
                {'error': 'Complaint not found'}, 
                status=status.HTTP_404_NOT_FOUND 
            ) 
    
class JobApplicationListCreateAPIView(generics.ListCreateAPIView): 
    queryset = JobApplication.objects.all().order_by('-created_at') 
    serializer_class = JobApplicationSerializer 

    def get(self, request, *args, **kwargs): 
        careers = self.get_queryset() 
        serializer = self.get_serializer(careers, many=True) 
        return Response(serializer.data, status=status.HTTP_200_OK) 


    def post(self, request, *args, **kwargs): 
    # Accept multipart/form-data or JSON (resume via request.FILES) 
        data = request.data.copy() 
        serializer = self.get_serializer(data=data) 
        if serializer.is_valid(): 
            serializer.save() 
            return Response({'message': 'Application submitted successfully', 'data': serializer.data}, status=status.HTTP_201_CREATED) 
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST) 
    
class JobApplicationDetailAPIView(generics.RetrieveUpdateDestroyAPIView): 
    queryset = JobApplication.objects.all() 
    serializer_class = JobApplicationSerializer 
    lookup_field = 'id' 

    def get(self, request, id=None, *args, **kwargs): 
        career = get_object_or_404(JobApplication, id=id) 
        serializer = self.get_serializer(career) 
        return Response(serializer.data, status=status.HTTP_200_OK) 
    
    def patch(self, request, id=None, *args, **kwargs): 
        career = get_object_or_404(JobApplication, id=id) 
        serializer = self.get_serializer(career, data=request.data, partial=True) 
        if serializer.is_valid(): 
            serializer.save() 
            return Response({'message': 'Updated successfully', 'data': serializer.data}, status=status.HTTP_200_OK) 
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST) 
    
    def delete(self, request, id=None, *args, **kwargs): 
        career = get_object_or_404(JobApplication, id=id) 
        career.delete() 
        return Response({'message': 'Deleted successfully'}, status=status.HTTP_204_NO_CONTENT) 
    
class CareerAPIView(APIView): 
    # GET: List all careers or a single career 
    def get(self, request, id=None): 
        if id: 
            try: 
                career = Career.objects.get(id=id) 
                serializer = CareerSerializer(career) 
                return Response(serializer.data, status=status.HTTP_200_OK) 
            except Career.DoesNotExist: 
                return Response( 
                    {"error": "Career post not found"}, 
                    status=status.HTTP_404_NOT_FOUND 
                ) 
        else: 
            careers = Career.objects.all().order_by("-created_at") 
            serializer = CareerSerializer(careers, many=True) 
            return Response(serializer.data, status=status.HTTP_200_OK) 
    
    # POST: Create a new career entry 
    def post(self, request): 
        serializer = CareerSerializer(data=request.data) 
        if serializer.is_valid(): 
            serializer.save() 
            return Response(serializer.data, status=status.HTTP_201_CREATED) 
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST) 

    # PUT: Update an existing career entry 
    def put(self, request, id): 
        try:
            career = Career.objects.get(id=id) 
        except Career.DoesNotExist: 
            return Response( 
                {"error": "Career post not found"}, 
                status=status.HTTP_404_NOT_FOUND 
            ) 
        serializer = CareerSerializer(career, data=request.data, partial=True) 
        if serializer.is_valid(): 
            serializer.save() 
            return Response(serializer.data, status=status.HTTP_200_OK) 
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST) 
    
    # DELETE: Delete a career entry 
    def delete(self, request, id): 
        try: 
            career = Career.objects.get(id=id) 
            career.delete() 
            return Response(status=status.HTTP_204_NO_CONTENT) 
        except Career.DoesNotExist: 
            return Response( 
                {"error": "Career post not found"}, 
                status=status.HTTP_404_NOT_FOUND 
            ) 
            
from rest_framework.generics import ( 
    ListCreateAPIView, 
    RetrieveUpdateDestroyAPIView 
) 
from rest_framework.parsers import MultiPartParser, FormParser 
from .models import News 
from .serializers import NewsSerializer 

class NewsListCreateView(ListCreateAPIView): 
    queryset = News.objects.all().order_by('-post_date') 
    serializer_class = NewsSerializer 
    parser_classes = [MultiPartParser, FormParser] 

class NewsDetailView(RetrieveUpdateDestroyAPIView): 
    queryset = News.objects.all() 
    serializer_class = NewsSerializer 
parser_classes = [MultiPartParser, FormParser] 