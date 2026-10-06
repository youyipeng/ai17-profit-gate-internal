"""Read only the explicitly named AI-17 writable Linear credential."""
import os


TARGET='AI17_LINEAR_WRITE_API_KEY'


def linear_write_key():
    if os.environ.get('LINEAR_WRITE_API_KEY'):
        return os.environ['LINEAR_WRITE_API_KEY']
    if os.name!='nt': return None
    import ctypes
    from ctypes import wintypes
    class FileTime(ctypes.Structure):
        _fields_=[('low',wintypes.DWORD),('high',wintypes.DWORD)]
    class Credential(ctypes.Structure):
        _fields_=[('flags',wintypes.DWORD),('type',wintypes.DWORD),('target',wintypes.LPWSTR),
            ('comment',wintypes.LPWSTR),('written',FileTime),('size',wintypes.DWORD),
            ('blob',ctypes.POINTER(ctypes.c_ubyte)),('persist',wintypes.DWORD),('attribute_count',wintypes.DWORD),
            ('attributes',ctypes.c_void_p),('target_alias',wintypes.LPWSTR),('username',wintypes.LPWSTR)]
    api=ctypes.WinDLL('Advapi32.dll',use_last_error=True)
    pointer=ctypes.POINTER(Credential)()
    api.CredReadW.argtypes=[wintypes.LPCWSTR,wintypes.DWORD,wintypes.DWORD,ctypes.POINTER(ctypes.POINTER(Credential))]
    api.CredReadW.restype=wintypes.BOOL
    api.CredFree.argtypes=[ctypes.c_void_p]
    api.CredFree.restype=None
    if not api.CredReadW(TARGET,1,0,ctypes.byref(pointer)): return None
    try:
        credential=pointer.contents
        if not credential.size or credential.size>5120: return None
        raw=ctypes.string_at(credential.blob,credential.size)
        try: return raw.decode('utf-16-le').rstrip('\x00')
        except UnicodeError: return None
    finally: api.CredFree(pointer)
