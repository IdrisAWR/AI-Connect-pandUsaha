<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class Document extends Model
{
    public const TYPES = ['PIRT', 'Sertifikat halal', 'Merek', 'Izin edar BPOM', 'NIB', 'Lainnya'];

    /** Days before expiry at which a reminder goes out; 0 covers the day itself and afterwards. */
    public const MILESTONES = [0, 7, 30, 90];

    protected $fillable = ['type', 'name', 'expires_at', 'reminded_at_days'];

    protected $appends = ['days_left'];

    protected function casts(): array
    {
        return ['expires_at' => 'date:Y-m-d'];
    }

    public function user()
    {
        return $this->belongsTo(User::class);
    }

    public function getDaysLeftAttribute(): ?int
    {
        return $this->expires_at ? (int) today()->diffInDays($this->expires_at) : null;
    }

    /** The milestone that is due and not yet sent, if any. */
    public function dueMilestone(): ?int
    {
        $left = $this->days_left;

        if ($left === null) {
            return null;
        }

        foreach (self::MILESTONES as $milestone) {
            if ($left <= $milestone) {
                return $this->reminded_at_days === null || $milestone < $this->reminded_at_days ? $milestone : null;
            }
        }

        return null;
    }
}
