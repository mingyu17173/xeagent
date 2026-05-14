"""
app/services/auth.py

身份验证与授权服务模块
负责处理 API 请求的身份验证（JWT/API Key）、用户会话管理及权限校验。
"""

import logging
from typing import Optional, Dict, Any
from fastapi import HTTPException, status, Depends, Request
from jose import jwt, JWTError
from passlib.context import CryptContext
from datetime import datetime, timedelta, timezone
from pydantic import BaseModel

from apps.utils.config import settings

logger = logging.getLogger(__name__)

# 密码加密上下文
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class TokenData(BaseModel):
    username: Optional[str] = None
    roles: Optional[list] = []


class AuthService:
    """
    认证服务类
    提供密码哈希、JWT 生成与验证、权限检查等功能
    """

    def __init__(self):
        self.secret_key = settings.SECRET_KEY
        self.algorithm = settings.ALGORITHM
        self.access_token_expire_minutes = settings.ACCESS_TOKEN_EXPIRE_MINUTES

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """验证明文密码与哈希密码是否匹配"""
        return pwd_context.verify(plain_password, hashed_password)

    def get_password_hash(self, password: str) -> str:
        """生成密码的哈希值"""
        return pwd_context.hash(password)

    def create_access_token(self, data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """
        创建 JWT Access Token
        :param data: 包含在 token 中的数据字典
        :param expires_delta: 过期时间增量
        :return: 编码后的 JWT 字符串
        """
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.now(timezone.utc) + expires_delta
        else:
            expire = datetime.now(timezone.utc) + timedelta(minutes=self.access_token_expire_minutes)

        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt

    def decode_token(self, token: str) -> TokenData:
        """
        解码并验证 JWT Token
        :param token: JWT 字符串
        :return: TokenData 对象
        :raises: HTTPException if token is invalid
        """
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            username: str = payload.get("sub")
            roles: list = payload.get("roles", [])
            if username is None:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid authentication credentials",
                    headers={"WWW-Authenticate": "Bearer"},
                )
            return TokenData(username=username, roles=roles)
        except JWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )

    async def get_current_user(self, request: Request) -> Dict[str, Any]:
        """
        从请求头中提取并验证当前用户
        通常作为 FastAPI 依赖项使用
        """
        authorization: str = request.headers.get("Authorization")
        if not authorization:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Not authenticated",
                headers={"WWW-Authenticate": "Bearer"},
            )

        scheme, _, token = authorization.partition(" ")
        if scheme.lower() != "bearer":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication scheme",
            )

        token_data = self.decode_token(token)
        # 这里可以进一步从数据库或缓存中获取完整用户信息
        # user = await get_user_from_db(token_data.username)
        # if user is None: raise ...

        return {
            "username": token_data.username,
            "roles": token_data.roles
        }

    def check_permission(self, user_roles: list, required_role: str) -> bool:
        """
        检查用户是否拥有指定角色
        :param user_roles: 用户拥有的角色列表
        :param required_role: 需要的角色
        :return: bool
        """
        return required_role in user_roles or "admin" in user_roles


# 单例模式，方便在依赖注入中使用
auth_service = AuthService()
