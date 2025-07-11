import { createRouter, createWebHistory } from 'vue-router';
import Home from '@/components/Home.vue'; // 引入你的视图组件
import Login from '@/components/Login.vue';
import Assessment from '@/components/assessment.vue';
import Register from '@/components/register.vue';
import Recommend from '@/components/recommend.vue';
import JobDetail from '@/components/JobDetail.vue'; // 使用路径别名导入
import ChatSquare from '@/components/ChatSquare.vue'; // 引入 ChatSquare 组件
import PersonalHR from '@/components/Personalhr.vue'
import { userTokenStore } from '@/store/token'
import Profile from '@/components/profile.vue'

const routes = [
    {
        path: '/',
        name: 'Home',
        component: Home,
    },

    {
        path: '/Admin',
        name: 'Admin',
        component: () => import('@/components/Admin.vue'),
        meta: {
            hideNav: true
        }
    },
    //   {
    //     path: '/JobDetail', // 或者使用其他的参数名
    //     name: 'JobDetail',
    //     component: JobDetail,
    //     meta: {
    //       hideNavbar: true
    //     }
    //   },

    {
        path: '/login',
        name: 'Login',
        component: Login,
    },
    {
        path: '/assessment',
        name: 'Assessment',
        component: Assessment,
    },
    {
        path: '/register',
        name: 'Register',
        component: Register,
    },
    {
        path: '/personalhr',
        name: 'PersonalHR',
        component: PersonalHR
    },
    {
        path: '/recommend',
        name: 'Recommend',
        component: Recommend,
    },
    {
        path: '/job/detail',
        name: 'JobDetail',
        component: JobDetail,
        props: true
    },
    {
        path: '/chatsquare',
        name: 'ChatSquare',
        component: ChatSquare
    },
    {
        path: '/reset-password',
        name: 'ResetPassword',
        component: () => import('../components/ResetPassword.vue')
    },
    {
        path: '/profile',
        name: 'Profile',
        component: Profile,
        meta: { requiresAuth: true }
    }
    // 更多路由...
];

const router = createRouter({
    history: createWebHistory(),
    routes,
    scrollBehavior(to, from, savedPosition) {
        if (savedPosition) {
            // 如果有保存的滚动位置，返回到该位置
            return savedPosition;
        } else {
            // 否则滚动到顶部
            return { top: 0 };
        }
    }
});

router.beforeEach((to, from, next) => {
    const tokenStore = userTokenStore()
    const token = tokenStore.getToken()
    console.log('路由守卫检查token:', token)

    // 需要登录的路由
    if (to.meta.requiresAuth) {
        if (!token) {
            next('/login')
        } else {
            next()
        }
    } else {
        next()
    }
})

export default router;
