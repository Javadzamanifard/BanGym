from kavenegar import KavenegarAPI

from environs import Env
env = Env()
env.read_env()
KAVENEGAR_API_KEY = env.str('KAVENEGARAPI')
SENDER = env.str('KAVENEGAR_SENDER')

def send_otp_code(phone, otp):
    try:
        api = KavenegarAPI(KAVENEGAR_API_KEY)
        params = {
            'sender': SENDER,           
            'receptor': phone,     
            'message': f'کد تایید شما: {otp}',
        }
        response = api.sms_send(params)
        return True
    except Exception as e:
        print(e)
        return False
