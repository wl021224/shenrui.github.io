// store/token.ts
import { defineStore } from 'pinia';

interface TokenState {
    token: string; // 定义 token 类型
}

export const userTokenStore = defineStore('token', {
    state: (): TokenState => ({
        token: '', // 初始化为空字符串
    }),
    actions: {
        setToken(token: string) {
            this.token = token;
        },
    },
});