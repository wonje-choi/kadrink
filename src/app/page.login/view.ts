import { OnInit } from '@angular/core';
import { Service } from '@wiz/libs/portal/season/service';
import { ALCOHOL_WARNINGS, PLATFORM_DISCLAIMERS } from '@wiz/libs/portal/liquor/compliance';

export class Component implements OnInit {

    public role: 'user' | 'admin' = 'user';
    public form = { email: '', password: '', is_adult: false };
    public signupForm = { email: '', password: '', name: '', mobile: '', is_adult: false };
    public mode: 'login' | 'signup' = 'login';
    public busy = false;
    public errorMsg = '';
    public infoMsg = '';
    public alcoholWarnings = ALCOHOL_WARNINGS;
    public disclaimers = PLATFORM_DISCLAIMERS;

    constructor(public service: Service) { }

    public async ngOnInit() {
        await this.service.init();
    }

    public setRole(r: 'user' | 'admin') {
        this.role = r;
        this.errorMsg = '';
        this.service.render();
    }

    public setMode(m: 'login' | 'signup') {
        this.mode = m;
        this.errorMsg = '';
        this.infoMsg = '';
        this.service.render();
    }

    public quickFill(email: string, pw: string) {
        this.form.email = email;
        this.form.password = pw;
        this.form.is_adult = true;
        this.service.render();
    }

    private redirectTarget(fallback: string) {
        try {
            const u = new URL(location.href);
            const r = u.searchParams.get('redirect');
            if (r && r.startsWith('/')) return r;
        } catch (e) { }
        return fallback;
    }

    public async submitLogin() {
        if (this.busy) return;
        this.errorMsg = '';
        const f = this.form;
        if (!f.email || !f.password) { this.errorMsg = '이메일과 비밀번호를 입력해 주세요.'; return; }
        if (!f.is_adult) { this.errorMsg = '만 19세 이상 확인이 필요합니다.'; return; }
        this.busy = true;
        await this.service.render();
        try {
            const fd = new FormData();
            fd.append('email', f.email);
            fd.append('password', f.password);
            fd.append('role', this.role);
            fd.append('is_adult', String(f.is_adult));
            const resp = await fetch('/api/auth/login', { method: 'POST', body: fd, credentials: 'same-origin' });
            const data = await resp.json();
            if (resp.ok && data && data.code === 200 && data.data && data.data.user) {
                const target = this.redirectTarget(data.data.redirect || '/');
                location.href = target;
                return;
            }
            this.errorMsg = (data && (data.data?.message || data.message)) || '로그인에 실패했습니다.';
        } catch (e) {
            this.errorMsg = '서버 통신에 실패했습니다.';
        }
        this.busy = false;
        await this.service.render();
    }

    public async submitSignup() {
        if (this.busy) return;
        this.errorMsg = '';
        this.infoMsg = '';
        const f = this.signupForm;
        if (!f.email || !f.password || !f.name) { this.errorMsg = '필수 항목을 입력해 주세요.'; return; }
        if (f.password.length < 6) { this.errorMsg = '비밀번호는 6자 이상이어야 합니다.'; return; }
        if (!f.is_adult) { this.errorMsg = '만 19세 이상 확인이 필요합니다.'; return; }
        this.busy = true;
        await this.service.render();
        try {
            const fd = new FormData();
            fd.append('email', f.email);
            fd.append('password', f.password);
            fd.append('name', f.name);
            fd.append('mobile', f.mobile || '');
            fd.append('is_adult', String(f.is_adult));
            const resp = await fetch('/api/auth/signup', { method: 'POST', body: fd, credentials: 'same-origin' });
            const data = await resp.json();
            if (resp.ok && data && data.code === 200) {
                location.href = '/';
                return;
            }
            this.errorMsg = (data && (data.data?.message || data.message)) || '회원가입에 실패했습니다.';
        } catch (e) {
            this.errorMsg = '서버 통신에 실패했습니다.';
        }
        this.busy = false;
        await this.service.render();
    }

    public socialNotice() {
        alert('소셜 로그인은 모의 기능입니다. 실제 인증은 동작하지 않습니다.');
    }
}
