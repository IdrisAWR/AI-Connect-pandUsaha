<?php

namespace App\Http\Controllers;

use App\Services\BusinessProfile;
use Illuminate\Http\RedirectResponse;
use Illuminate\Http\Request;
use Inertia\Inertia;
use Inertia\Response;

class BusinessProfileController extends Controller
{
    public function show(Request $request, BusinessProfile $profile): Response
    {
        return Inertia::render('business-profile', [
            'profile' => $profile->values($request->user()),
            'locked' => $request->user()->business_profile_locked ?? [],
            'canRead' => BusinessProfile::configured(),
        ]);
    }

    public function update(Request $request, BusinessProfile $profile): RedirectResponse
    {
        $rules = array_fill_keys(array_keys(BusinessProfile::FIELDS), ['nullable', 'string', 'max:200']);
        $profile->edit($request->user(), $request->validate($rules));

        return back();
    }

    /** Re-reads the three most recent conversations, oldest first so newer facts win. */
    public function refresh(Request $request, BusinessProfile $profile): RedirectResponse
    {
        $messages = $request->user()->consultations()->latest('updated_at')->limit(3)->get()
            ->reverse()->flatMap(fn ($consultation) => $consultation->messages)->values()->all();

        if ($messages === []) {
            return back()->withErrors(['profile' => __('Belum ada percakapan yang bisa dibaca.')]);
        }

        return $profile->learn($request->user(), $messages)
            ? back()
            : back()->withErrors(['profile' => __('Percakapan belum berhasil dibaca. Silakan coba lagi.')]);
    }

    public function destroy(Request $request): RedirectResponse
    {
        $request->user()->forceFill(['business_name' => null, 'business_profile' => null, 'business_profile_locked' => null])->save();

        return back();
    }
}
