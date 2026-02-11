class CommonConstant:
    """
    常用常量

    PASSWORD_ERROR_COUNT: 密码错误次数
    WWW: www主域
    HTTP: http请求
    HTTPS: https请求
    YES: 是否为系统默认（是）
    NO: 是否为系统默认（否）
    DEPT_NORMAL: 部门正常状态
    DEPT_DISABLE: 部门停用状态
    """

    PASSWORD_ERROR_COUNT = 5
    WWW = 'www.'
    HTTP = 'http://'
    HTTPS = 'https://'
    YES = 'Y'
    NO = 'N'
    DEPT_NORMAL = '0'
    DEPT_DISABLE = '1'


class HttpStatusConstant:
    """
    返回状态码

    SUCCESS: 操作成功
    UNAUTHORIZED: 未授权
    FORBIDDEN: 访问受限，授权过期
    ERROR: 系统内部错误
    WARN: 系统警告消息
    """

    SUCCESS = 200
    UNAUTHORIZED = 401
    FORBIDDEN = 403
    ERROR = 500
    WARN = 601


class MenuConstant:
    """
    菜单常量

    TYPE_DIR: 菜单类型（目录）
    TYPE_MENU: 菜单类型（菜单）
    TYPE_BUTTON: 菜单类型（按钮）
    YES_FRAME: 是否菜单外链（是）
    NO_FRAME: 是否菜单外链（否）
    LAYOUT: Layout组件标识
    PARENT_VIEW: ParentView组件标识
    INNER_LINK: InnerLink组件标识
    """

    TYPE_DIR = 'M'
    TYPE_MENU = 'C'
    TYPE_BUTTON = 'F'
    YES_FRAME = 0
    NO_FRAME = 1
    LAYOUT = 'Layout'
    PARENT_VIEW = 'ParentView'
    INNER_LINK = 'InnerLink'